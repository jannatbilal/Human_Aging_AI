import sqlite3
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"


def setup_review_history():
    conn = sqlite3.connect(str(DB_PATH))

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS review_history (
                history_id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_type TEXT NOT NULL,
                record_id INTEGER NOT NULL,
                previous_status TEXT,
                new_status TEXT NOT NULL,
                reviewed_at TEXT NOT NULL
            )
        """)

        conn.commit()

        return {
            "status": "success",
            "message": "Review history system is ready."
        }

    finally:
        conn.close()


def record_review_history(
    record_type,
    record_id,
    previous_status,
    new_status
):
    conn = sqlite3.connect(str(DB_PATH))

    try:
        if record_type not in (
            "research_evidence",
            "gene_compound_link"
        ):
            raise ValueError("Invalid record type.")

        conn.execute("""
            INSERT INTO review_history (
                record_type,
                record_id,
                previous_status,
                new_status,
                reviewed_at
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            record_type,
            record_id,
            previous_status,
            new_status,
            datetime.now(timezone.utc).isoformat()
        ))

        conn.commit()

        return {
            "status": "success",
            "message": "Review history recorded."
        }

    finally:
        conn.close()


def get_review_history(
    record_type=None,
    record_id=None,
    limit=100
):
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    try:
        if not isinstance(limit, int) or not 1 <= limit <= 1000:
            raise ValueError("Limit must be between 1 and 1000.")

        query = "SELECT * FROM review_history WHERE 1=1"
        params = []

        if record_type is not None:
            if record_type not in (
                "research_evidence",
                "gene_compound_link"
            ):
                raise ValueError("Invalid record type.")

            query += " AND record_type = ?"
            params.append(record_type)

        if record_id is not None:
            query += " AND record_id = ?"
            params.append(record_id)

        query += " ORDER BY history_id DESC LIMIT ?"
        params.append(limit)

        rows = conn.execute(query, params).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()