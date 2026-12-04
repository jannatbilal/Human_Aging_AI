import sqlite3
from pathlib import Path
from datetime import datetime, timezone


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"

VALID_REVIEW_STATUSES = {"pending", "approved", "rejected"}
VALID_FILTER_STATUSES = VALID_REVIEW_STATUSES | {"all"}

REVIEW_TABLES = {
    "research_evidence": "evidence_id",
    "gene_compound_links": "link_id"
}

VALID_RECORD_TYPES = {
    "research_evidence",
    "gene_compound_link"
}


def get_connection():
    connection = sqlite3.connect(
        str(DB_PATH),
        timeout=30
    )
    connection.row_factory = sqlite3.Row
    return connection


def _validate_status(status, allow_all=False):
    if not isinstance(status, str):
        raise ValueError("Review status must be a string.")

    status = status.strip().lower()

    allowed = (
        VALID_FILTER_STATUSES
        if allow_all
        else VALID_REVIEW_STATUSES
    )

    if status not in allowed:
        raise ValueError(
            "Invalid review status. Use pending, approved, rejected"
            + (", or all." if allow_all else ".")
        )

    return status


def _validate_limit(limit):
    if (
        isinstance(limit, bool)
        or not isinstance(limit, int)
        or not 1 <= limit <= 500
    ):
        raise ValueError("Limit must be between 1 and 500.")


def _validate_record_id(record_id, field_name):
    if (
        isinstance(record_id, bool)
        or not isinstance(record_id, int)
        or record_id <= 0
    ):
        raise ValueError(f"A valid {field_name} is required.")


def _ensure_history_table(connection):
    connection.execute("""
        CREATE TABLE IF NOT EXISTS review_history (
            history_id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_type TEXT NOT NULL,
            record_id INTEGER NOT NULL,
            previous_status TEXT,
            new_status TEXT NOT NULL,
            reviewed_at TEXT NOT NULL
        )
    """)

    connection.execute("""
        CREATE INDEX IF NOT EXISTS
        idx_review_history_record
        ON review_history(record_type, record_id)
    """)

    connection.execute("""
        CREATE INDEX IF NOT EXISTS
        idx_review_history_reviewed_at
        ON review_history(reviewed_at)
    """)


def _ensure_review_status_column(connection, table):
    if table not in REVIEW_TABLES:
        raise ValueError("Invalid review table.")

    columns = {
        row["name"]
        for row in connection.execute(
            f"PRAGMA table_info({table})"
        ).fetchall()
    }

    if not columns:
        raise ValueError(f"{table} table does not exist.")

    if "review_status" not in columns:
        connection.execute(f"""
            ALTER TABLE {table}
            ADD COLUMN review_status TEXT DEFAULT 'pending'
        """)

    connection.execute(f"""
        UPDATE {table}
        SET review_status = 'pending'
        WHERE review_status IS NULL
           OR TRIM(review_status) = ''
    """)


def _save_history(
    connection,
    record_type,
    record_id,
    previous_status,
    new_status
):
    connection.execute("""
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


def setup_review_system():
    """Initialize review columns and review history."""

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        for table in REVIEW_TABLES:
            _ensure_review_status_column(connection, table)

        _ensure_history_table(connection)

        connection.commit()

        return {
            "status": "success",
            "message": (
                "Review system and automatic review history "
                "are ready."
            )
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def _update_review(
    table,
    record_id,
    status,
    record_type,
    id_column,
    not_found_message,
    unchanged_message,
    success_message
):
    status = _validate_status(status)
    _validate_record_id(record_id, id_column)

    if table not in REVIEW_TABLES:
        raise ValueError("Invalid review table.")

    if REVIEW_TABLES[table] != id_column:
        raise ValueError("Invalid review ID column.")

    expected_record_type = (
        "research_evidence"
        if table == "research_evidence"
        else "gene_compound_link"
    )

    if record_type != expected_record_type:
        raise ValueError("Invalid review record type.")

    connection = get_connection()

    try:
        # Acquire the write lock before reading the old status.
        connection.execute("BEGIN IMMEDIATE")

        _ensure_review_status_column(connection, table)
        _ensure_history_table(connection)

        record = connection.execute(
            f"""
            SELECT review_status
            FROM {table}
            WHERE {id_column} = ?
            """,
            (record_id,)
        ).fetchone()

        if not record:
            raise ValueError(not_found_message)

        previous_status = (
            (record["review_status"] or "pending")
            .strip()
            .lower()
        )

        if previous_status not in VALID_REVIEW_STATUSES:
            previous_status = "pending"

        if previous_status == status:
            connection.commit()

            return {
                "status": "unchanged",
                "message": unchanged_message,
                id_column: record_id,
                "review_status": status
            }

        connection.execute(
            f"""
            UPDATE {table}
            SET review_status = ?
            WHERE {id_column} = ?
            """,
            (status, record_id)
        )

        _save_history(
            connection,
            record_type,
            record_id,
            previous_status,
            status
        )

        connection.commit()

        return {
            "status": "success",
            "message": success_message,
            id_column: record_id,
            "previous_status": previous_status,
            "review_status": status
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def review_evidence(evidence_id, status):
    """Approve, reject, or return research evidence to pending."""

    return _update_review(
        table="research_evidence",
        record_id=evidence_id,
        status=status,
        record_type="research_evidence",
        id_column="evidence_id",
        not_found_message="Research evidence not found.",
        unchanged_message="Research evidence already has this status.",
        success_message=(
            "Research evidence reviewed and history saved."
        )
    )


def get_review_records(status="pending", limit=50):
    """Get research evidence records by review status."""

    status = _validate_status(status, allow_all=True)
    _validate_limit(limit)

    connection = get_connection()

    try:
        _ensure_review_status_column(
            connection,
            "research_evidence"
        )

        if status == "all":
            cursor = connection.execute("""
                SELECT *
                FROM research_evidence
                ORDER BY evidence_id DESC
                LIMIT ?
            """, (limit,))
        else:
            cursor = connection.execute("""
                SELECT *
                FROM research_evidence
                WHERE LOWER(TRIM(COALESCE(review_status, 'pending'))) = ?
                ORDER BY evidence_id DESC
                LIMIT ?
            """, (status, limit))

        rows = [dict(row) for row in cursor.fetchall()]

        connection.commit()
        return rows

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def review_gene_compound_link(link_id, status):
    """Review a gene-compound relationship and save its history."""

    return _update_review(
        table="gene_compound_links",
        record_id=link_id,
        status=status,
        record_type="gene_compound_link",
        id_column="link_id",
        not_found_message="Gene-compound relationship not found.",
        unchanged_message=(
            "Gene-compound relationship already has this status."
        ),
        success_message=(
            "Gene-compound relationship reviewed "
            "and history saved."
        )
    )


def get_gene_compound_review_records(
    status="pending",
    limit=50
):
    """Get gene-compound relationships with gene and compound names."""

    status = _validate_status(status, allow_all=True)
    _validate_limit(limit)

    connection = get_connection()

    try:
        _ensure_review_status_column(
            connection,
            "gene_compound_links"
        )

        query = """
            SELECT
                l.*,
                g.gene_symbol,
                c.compound_name
            FROM gene_compound_links AS l
            JOIN genes AS g
                ON g.gene_id = l.gene_id
            JOIN compounds AS c
                ON c.compound_id = l.compound_id
        """

        if status == "all":
            query += """
                ORDER BY l.link_id DESC
                LIMIT ?
            """
            params = (limit,)
        else:
            query += """
                WHERE LOWER(TRIM(COALESCE(l.review_status, 'pending'))) = ?
                ORDER BY l.link_id DESC
                LIMIT ?
            """
            params = (status, limit)

        rows = connection.execute(
            query,
            params
        ).fetchall()

        connection.commit()
        return [dict(row) for row in rows]

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_review_history(
    record_type=None,
    record_id=None,
    limit=100
):
    """Retrieve review history, optionally filtered by record."""

    _validate_limit(limit)

    if (
        record_type is not None
        and record_type not in VALID_RECORD_TYPES
    ):
        raise ValueError("Invalid record type.")

    if record_id is not None:
        _validate_record_id(record_id, "record_id")

    connection = get_connection()

    try:
        _ensure_history_table(connection)

        query = "SELECT * FROM review_history WHERE 1=1"
        params = []

        if record_type is not None:
            query += " AND record_type = ?"
            params.append(record_type)

        if record_id is not None:
            query += " AND record_id = ?"
            params.append(record_id)

        query += " ORDER BY history_id DESC LIMIT ?"
        params.append(limit)

        rows = connection.execute(
            query,
            params
        ).fetchall()

        connection.commit()
        return [dict(row) for row in rows]

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()