import sqlite3
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"
BACKUP_DIR = BASE_DIR / "database" / "backups"

BACKUP_PREFIX = "aging_platform_backup_"
BACKUP_SUFFIX = ".db"


def create_database_backup():
    """Create a verified SQLite database backup."""

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = BACKUP_DIR / (
        f"{BACKUP_PREFIX}{timestamp}{BACKUP_SUFFIX}"
    )

    source = None
    destination = None

    try:
        source = sqlite3.connect(
            str(DB_PATH),
            timeout=30
        )

        destination = sqlite3.connect(
            str(backup_path),
            timeout=30
        )

        source.backup(destination)

        integrity = destination.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        foreign_key_errors = destination.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        destination.commit()

        if integrity != "ok" or foreign_key_errors:
            raise RuntimeError(
                "Backup verification failed. "
                f"Integrity: {integrity}; "
                f"Foreign key errors: {len(foreign_key_errors)}"
            )

        return {
            "status": "success",
            "message": "Database backup created and verified.",
            "file_name": backup_path.name,
            "location": str(backup_path),
            "size_bytes": backup_path.stat().st_size,
            "integrity": integrity,
            "foreign_key_errors": 0
        }

    except Exception:
        if backup_path.exists():
            backup_path.unlink()
        raise

    finally:
        if destination is not None:
            destination.close()

        if source is not None:
            source.close()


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
    """Safely verify a selected backup database."""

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

    conn = None

    try:
        conn = sqlite3.connect(
            resolved_backup.as_uri() + "?mode=ro",
            uri=True,
            timeout=30
        )

        integrity = conn.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        foreign_key_errors = conn.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        valid = (
            integrity == "ok"
            and len(foreign_key_errors) == 0
        )

        return {
            "file_name": file_name,
            "status": "valid" if valid else "corrupt",
            "integrity": integrity,
            "foreign_key_errors": len(foreign_key_errors),
            "message": (
                "Backup is valid."
                if valid
                else "Backup verification found errors."
            )
        }

    finally:
        if conn is not None:
            conn.close()