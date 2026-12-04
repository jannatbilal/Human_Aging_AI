import sqlite3
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"



def update_evidence(
    link_id,
    evidence_type=None,
    evidence_source=None,
    evidence_notes=None,
    pubmed_id=None,
    doi=None
):
    if (
        not isinstance(link_id, int)
        or isinstance(link_id, bool)
        or link_id < 1
    ):
        raise ValueError("Link ID must be a positive integer.")

    updates = {
        "evidence_type": evidence_type,
        "evidence_source": evidence_source,
        "evidence_notes": evidence_notes,
        "pubmed_id": pubmed_id,
        "doi": doi
    }

    updates = {
        key: value
        for key, value in updates.items()
        if value is not None
    }

    if not updates:
        raise ValueError("At least one evidence field must be provided.")

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        conn.execute("BEGIN IMMEDIATE")

        columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(gene_compound_links)"
            ).fetchall()
        }

        required_columns = set(updates) | {
            "link_id",
            "review_status"
        }

        missing = required_columns - columns

        if missing:
            raise ValueError(
                f"Missing database columns: {', '.join(sorted(missing))}"
            )

        record = conn.execute(
            """
            SELECT review_status
            FROM gene_compound_links
            WHERE link_id = ?
            """,
            (link_id,)
        ).fetchone()

        if not record:
            raise ValueError("Compound link not found.")

        previous_status = (
            (record["review_status"] or "pending")
            .strip()
            .lower()
        )

        if previous_status not in {"pending", "approved", "rejected"}:
            previous_status = "pending"

        assignments = ", ".join(
            f'"{column}" = ?' for column in updates
        )

        conn.execute(
            f"""
            UPDATE gene_compound_links
            SET {assignments},
                review_status = 'pending'
            WHERE link_id = ?
            """,
            (*updates.values(), link_id)
        )

        if previous_status != "pending":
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
                "gene_compound_link",
                link_id,
                previous_status,
                "pending",
                datetime.now(timezone.utc).isoformat()
            ))

        conn.commit()

        return {
            "link_id": link_id,
            "updated_fields": list(updates.keys()),
            "previous_status": previous_status,
            "review_status": "pending",
            "message": "Evidence updated. Review status is now pending."
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
