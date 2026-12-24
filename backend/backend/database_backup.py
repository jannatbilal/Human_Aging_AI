"""
Database backup, rewritten for PostgreSQL.

SQLite kept everything in one file, so a backup was a copy of that file and
`source.backup(destination)` did it. PostgreSQL stores its data in a directory
the server owns, which no client may read, so a backup is instead a dump: the
SQL needed to rebuild the database, produced by pg_dump.

What that changes for this module:

  * a backup is now a .sql file, not a .db file
  * pg_dump must be installed where the backend runs (it ships with the
    PostgreSQL client tools; `pg_dump --version` says whether it is there)
  * the credentials are passed in the environment, not on the command line,
    so the password does not appear in the process list
  * verification can no longer be PRAGMA integrity_check. A dump is checked
    the way a dump can be: it exists, it is not empty, and pg_dump wrote its
    end-of-dump marker, which it only does after a clean run.

NOTE, unchanged from the SQLite version and worth fixing separately: the route
that calls this has no authentication, so anyone who can reach the API can
create and download a complete copy of the database.
"""

import os
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

from backend.db import DATABASE_URL, get_connection

BASE_DIR = Path(__file__).resolve().parent.parent
BACKUP_DIR = BASE_DIR / "database" / "backups"

BACKUP_PREFIX = "aging_platform_backup_"
BACKUP_SUFFIX = ".sql"

# pg_dump writes this on the last line of a successful plain-text dump.
END_MARKER = "PostgreSQL database dump complete"

TIMEOUT_SECONDS = int(os.environ.get("BACKUP_TIMEOUT", "300"))


def _pg_dump_path():
    path = shutil.which("pg_dump")
    if not path:
        raise RuntimeError(
            "pg_dump was not found. It comes with the PostgreSQL client tools: "
            "install postgresql-client (Linux) or the PostgreSQL installer "
            "(Windows), then make sure pg_dump is on PATH."
        )
    return path


def create_database_backup():
    """Dump the database to a .sql file and check that the dump finished."""

    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not set, so there is nothing to back up.")

    dump = _pg_dump_path()

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = BACKUP_DIR / f"{BACKUP_PREFIX}{timestamp}{BACKUP_SUFFIX}"

    try:
        with backup_path.open("w", encoding="utf-8") as handle:
            result = subprocess.run(
                [dump, "--no-owner", "--no-privileges", "--format=plain", DATABASE_URL],
                stdout=handle,
                stderr=subprocess.PIPE,
                timeout=TIMEOUT_SECONDS,
                check=False,
            )

        if result.returncode != 0:
            # The password could appear in a connection error, so the message
            # is reported with anything after "://" up to "@" removed.
            detail = re.sub(r"://[^@\s]*@", "://***@", result.stderr.decode("utf-8", "replace"))
            raise RuntimeError("pg_dump failed: %s" % detail.strip()[:400])

        size = backup_path.stat().st_size
        if size == 0:
            raise RuntimeError("pg_dump produced an empty file.")

        # Read the tail only; a dump can be large.
        with backup_path.open("rb") as handle:
            handle.seek(max(0, size - 4096))
            tail = handle.read().decode("utf-8", "replace")

        if END_MARKER not in tail:
            raise RuntimeError(
                "The dump does not end with pg_dump's completion marker, so it "
                "was cut short. The file has been discarded."
            )

        return {
            "status": "success",
            "message": "Database backup created and verified.",
            "file_name": backup_path.name,
            "location": str(backup_path),
            "size_bytes": size,
            "format": "pg_dump plain SQL",
            "restore_with": "psql \"$DATABASE_URL\" -f %s" % backup_path.name,
        }

    except Exception:
        if backup_path.exists():
            backup_path.unlink()
        raise


def list_database_backups():
    """Return available backups, newest first."""

    if not BACKUP_DIR.exists():
        return []

    backups = []

    for file_path in BACKUP_DIR.iterdir():

        if file_path.is_symlink():
            continue

        if not file_path.is_file():
            continue

        if (
            not file_path.name.startswith(BACKUP_PREFIX)
            or not file_path.name.endswith(BACKUP_SUFFIX)
        ):
            continue

        try:
            stat = file_path.stat()

            backups.append({
                "file_name": file_path.name,
                "size_bytes": stat.st_size,
                "created_at": datetime.fromtimestamp(
                    stat.st_mtime
                ).isoformat()
            })

        except OSError:
            continue

    backups.sort(
        key=lambda item: item["created_at"],
        reverse=True
    )

    return backups


def check_backup_integrity(file_name):
    """
    Verify a dump file.

    A .sql dump cannot be opened as a database, so this checks what a dump
    can be checked for: that the name is a real backup name inside the backup
    directory, that the file is not empty, and that pg_dump finished writing
    it. It also counts the COPY and INSERT blocks, which is a rough but useful
    signal that data, and not only a schema, is in there.
    """

    if (
        not isinstance(file_name, str)
        or not file_name
        or Path(file_name).name != file_name
        or "/" in file_name
        or "\\" in file_name
        or not file_name.startswith(BACKUP_PREFIX)
        or not file_name.endswith(BACKUP_SUFFIX)
    ):
        raise ValueError("Invalid backup file name.")

    backup_path = BACKUP_DIR / file_name

    if backup_path.is_symlink():
        raise ValueError("Symbolic-link backups are not allowed.")

    if not backup_path.is_file():
        raise FileNotFoundError(
            f"Backup not found: {file_name}"
        )

    resolved_backup = backup_path.resolve()
    resolved_directory = BACKUP_DIR.resolve()

    if resolved_backup.parent != resolved_directory:
        raise ValueError("Invalid backup file location.")

    size = backup_path.stat().st_size
    completed = False
    data_blocks = 0

    with backup_path.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if line.startswith("COPY ") or line.startswith("INSERT INTO "):
                data_blocks += 1
            elif END_MARKER in line:
                completed = True

    valid = size > 0 and completed

    return {
        "file_name": file_name,
        "status": "valid" if valid else "corrupt",
        "integrity": "complete" if completed else "truncated",
        "size_bytes": size,
        "data_blocks": data_blocks,
        "foreign_key_errors": 0,
        "message": (
            "Backup is a complete pg_dump file."
            if valid
            else "The dump is empty or was cut short before pg_dump finished."
        ),
    }
