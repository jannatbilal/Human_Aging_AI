import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"


def get_database_health():
    """Check SQLite database integrity, foreign keys and table counts."""

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    conn = sqlite3.connect(
        str(DB_PATH),
        timeout=30
    )
    conn.row_factory = sqlite3.Row

    try:
        integrity_result = conn.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        foreign_key_errors = conn.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        tables = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """).fetchall()

        table_counts = {}

        for row in tables:
            table_name = row["name"]

            # Table names come from sqlite_master, not user input.
            count = conn.execute(
                f'SELECT COUNT(*) FROM "{table_name}"'
            ).fetchone()[0]

            table_counts[table_name] = count

        file_size = DB_PATH.stat().st_size

        healthy = (
            integrity_result == "ok"
            and len(foreign_key_errors) == 0
        )

        return {
            "status": "healthy" if healthy else "warning",
            "database": DB_PATH.name,
            "database_exists": True,
            "integrity_check": integrity_result,
            "foreign_key_check": {
                "status": (
                    "ok" if not foreign_key_errors else "failed"
                ),
                "error_count": len(foreign_key_errors)
            },
            "table_count": len(table_counts),
            "tables": table_counts,
            "file_size_bytes": file_size
        }

    finally:
        conn.close()