from backend.db import get_connection, table_columns, insert_returning_id
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"


def setup_compound_evidence():
    conn = get_connection()

    try:
        table_exists = conn.execute(
            "SELECT to_regclass(%s) AS present", ("gene_compound_links",)
        ).fetchone()["present"]

        if not table_exists:
            raise ValueError(
                "gene_compound_links table does not exist."
            )

        columns = list(table_columns(conn, "gene_compound_links"))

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