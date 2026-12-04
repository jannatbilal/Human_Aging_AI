import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"

VALID_STATUSES = {"pending", "approved", "rejected"}

REVIEW_TABLES = {
    "research_evidence",
    "gene_compound_links"
}


def _ensure_review_columns(conn):
    """Ensure review_status exists and blank values become pending."""

    for table in REVIEW_TABLES:
        columns = {
            row["name"]
            for row in conn.execute(
                f"PRAGMA table_info({table})"
            ).fetchall()
        }

        if not columns:
            raise RuntimeError(
                f"Required table '{table}' does not exist."
            )

        if "review_status" not in columns:
            conn.execute(f"""
                ALTER TABLE {table}
                ADD COLUMN review_status TEXT DEFAULT 'pending'
            """)

        conn.execute(f"""
            UPDATE {table}
            SET review_status = 'pending'
            WHERE review_status IS NULL
               OR TRIM(review_status) = ''
        """)


def _get_status_counts(conn, table):
    """Return total, approved, pending, rejected and invalid counts."""

    if table not in REVIEW_TABLES:
        raise ValueError("Invalid analytics table.")

    row = conn.execute(f"""
        SELECT
            COUNT(*) AS total,

            SUM(CASE
                WHEN LOWER(TRIM(COALESCE(review_status, 'pending')))
                    = 'approved'
                THEN 1 ELSE 0 END
            ) AS approved,

            SUM(CASE
                WHEN LOWER(TRIM(COALESCE(review_status, 'pending')))
                    = 'pending'
                THEN 1 ELSE 0 END
            ) AS pending,

            SUM(CASE
                WHEN LOWER(TRIM(COALESCE(review_status, 'pending')))
                    = 'rejected'
                THEN 1 ELSE 0 END
            ) AS rejected,

            SUM(CASE
                WHEN LOWER(TRIM(COALESCE(review_status, 'pending')))
                    NOT IN ('approved', 'pending', 'rejected')
                THEN 1 ELSE 0 END
            ) AS invalid

        FROM {table}
    """).fetchone()

    return {
        "total": row["total"] or 0,
        "approved": row["approved"] or 0,
        "pending": row["pending"] or 0,
        "rejected": row["rejected"] or 0,
        "invalid": row["invalid"] or 0
    }


def _get_gene_wise_analytics(conn):
    """Return review statistics grouped by gene."""

    rows = conn.execute("""
        SELECT
            g.gene_id,
            g.gene_symbol,

            (
                SELECT COUNT(*)
                FROM research_evidence re
                WHERE LOWER(TRIM(re.gene_symbol))
                    = LOWER(TRIM(g.gene_symbol))
            ) AS total_papers,

            (
                SELECT COUNT(*)
                FROM research_evidence re
                WHERE LOWER(TRIM(re.gene_symbol))
                    = LOWER(TRIM(g.gene_symbol))
                AND LOWER(TRIM(COALESCE(re.review_status, 'pending')))
                    = 'approved'
            ) AS approved_papers,

            (
                SELECT COUNT(*)
                FROM research_evidence re
                WHERE LOWER(TRIM(re.gene_symbol))
                    = LOWER(TRIM(g.gene_symbol))
                AND LOWER(TRIM(COALESCE(re.review_status, 'pending')))
                    = 'pending'
            ) AS pending_papers,

            (
                SELECT COUNT(*)
                FROM research_evidence re
                WHERE LOWER(TRIM(re.gene_symbol))
                    = LOWER(TRIM(g.gene_symbol))
                AND LOWER(TRIM(COALESCE(re.review_status, 'pending')))
                    = 'rejected'
            ) AS rejected_papers,

            (
                SELECT COUNT(*)
                FROM research_evidence re
                WHERE LOWER(TRIM(re.gene_symbol))
                    = LOWER(TRIM(g.gene_symbol))
                AND LOWER(TRIM(COALESCE(re.review_status, 'pending')))
                    NOT IN ('approved', 'pending', 'rejected')
            ) AS invalid_papers,

            (
                SELECT COUNT(*)
                FROM gene_compound_links l
                WHERE l.gene_id = g.gene_id
            ) AS total_compound_links,

            (
                SELECT COUNT(*)
                FROM gene_compound_links l
                WHERE l.gene_id = g.gene_id
                AND LOWER(TRIM(COALESCE(l.review_status, 'pending')))
                    = 'approved'
            ) AS approved_compound_links,

            (
                SELECT COUNT(*)
                FROM gene_compound_links l
                WHERE l.gene_id = g.gene_id
                AND LOWER(TRIM(COALESCE(l.review_status, 'pending')))
                    = 'pending'
            ) AS pending_compound_links,

            (
                SELECT COUNT(*)
                FROM gene_compound_links l
                WHERE l.gene_id = g.gene_id
                AND LOWER(TRIM(COALESCE(l.review_status, 'pending')))
                    = 'rejected'
            ) AS rejected_compound_links,

            (
                SELECT COUNT(*)
                FROM gene_compound_links l
                WHERE l.gene_id = g.gene_id
                AND LOWER(TRIM(COALESCE(l.review_status, 'pending')))
                    NOT IN ('approved', 'pending', 'rejected')
            ) AS invalid_compound_links

        FROM genes g

        WHERE EXISTS (
            SELECT 1
            FROM research_evidence re
            WHERE LOWER(TRIM(re.gene_symbol))
                = LOWER(TRIM(g.gene_symbol))
        )
        OR EXISTS (
            SELECT 1
            FROM gene_compound_links l
            WHERE l.gene_id = g.gene_id
        )

        ORDER BY g.gene_symbol COLLATE NOCASE
    """).fetchall()

    return [dict(row) for row in rows]


def _get_history_analytics(conn):
    """Return review history statistics when available."""

    table = conn.execute("""
        SELECT 1
        FROM sqlite_master
        WHERE type = 'table'
        AND name = 'review_history'
    """).fetchone()

    if not table:
        return {
            "available": False,
            "total": 0,
            "by_record_type": []
        }

    columns = {
        row["name"]
        for row in conn.execute(
            "PRAGMA table_info(review_history)"
        ).fetchall()
    }

    total = conn.execute("""
        SELECT COUNT(*)
        FROM review_history
    """).fetchone()[0]

    if "record_type" not in columns:
        return {
            "available": True,
            "total": total,
            "by_record_type": []
        }

    rows = conn.execute("""
        SELECT
            record_type,
            COUNT(*) AS total_actions
        FROM review_history
        GROUP BY record_type
        ORDER BY record_type
    """).fetchall()

    return {
        "available": True,
        "total": total,
        "by_record_type": [
            dict(row) for row in rows
        ]
    }


def get_review_analytics():
    """Return combined research and gene-compound review analytics."""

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
        _ensure_review_columns(conn)
        conn.commit()

        research = _get_status_counts(
            conn,
            "research_evidence"
        )

        relationships = _get_status_counts(
            conn,
            "gene_compound_links"
        )

        gene_analytics = _get_gene_wise_analytics(conn)
        history = _get_history_analytics(conn)

        return {
            "status": "success",

            "research_evidence": research,

            "gene_compound_relationships": relationships,

            "overall": {
                "total_reviewable_records": (
                    research["total"] + relationships["total"]
                ),
                "approved_records": (
                    research["approved"] + relationships["approved"]
                ),
                "pending_records": (
                    research["pending"] + relationships["pending"]
                ),
                "rejected_records": (
                    research["rejected"] + relationships["rejected"]
                ),
                "invalid_status_records": (
                    research["invalid"] + relationships["invalid"]
                )
            },

            "review_history": history,

            "gene_wise_analytics": gene_analytics,

            "total_genes_with_review_records": len(gene_analytics)
        }

    finally:
        conn.close()