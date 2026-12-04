import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"


def setup_compound_evidence():
    conn = sqlite3.connect(DB_PATH)

    try:
        table_exists = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name = 'gene_compound_links'
        """).fetchone()

        if not table_exists:
            raise ValueError(
                "gene_compound_links table does not exist."
            )

        columns = [
            row[1]
            for row in conn.execute(
                "PRAGMA table_info(gene_compound_links)"
            ).fetchall()
        ]

        added_fields = []

        for field in ["pubmed_id", "doi"]:
            if field not in columns:
                conn.execute(
                    f'ALTER TABLE gene_compound_links '
                    f'ADD COLUMN "{field}" TEXT'
                )
                added_fields.append(field)

        conn.commit()

        return {
            "message": "Compound evidence fields are ready.",
            "added_fields": added_fields,
            "status": "success"
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()