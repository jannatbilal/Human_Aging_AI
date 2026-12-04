import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"

VALID_REVIEW_STATUSES = {
    "pending",
    "approved",
    "rejected"
}


def get_connection():
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    conn = sqlite3.connect(str(DB_PATH), timeout=30)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_review_status_column(conn):
    columns = {
        row["name"]
        for row in conn.execute(
            "PRAGMA table_info(gene_compound_links)"
        ).fetchall()
    }

    if not columns:
        raise RuntimeError(
            "gene_compound_links table does not exist."
        )

    if "review_status" not in columns:
        conn.execute("""
            ALTER TABLE gene_compound_links
            ADD COLUMN review_status TEXT DEFAULT 'pending'
        """)


# V3 (2026-12-04): optional columns for Under review / Uncertain display.
# Same IF NOT EXISTS pattern as ensure_review_status_column().
# All columns are TEXT, nullable, no default. Existing rows are untouched.
V3_LINK_COLUMNS = [
    ("source_url", "TEXT"),
    ("proof_level", "TEXT"),
    ("aging_evidence", "TEXT"),
    ("activity_value", "TEXT"),
    ("limitations_text", "TEXT"),
    ("chembl_assay_id", "TEXT"),
]


def ensure_v3_link_columns(conn):
    columns = {
        row["name"]
        for row in conn.execute(
            "PRAGMA table_info(gene_compound_links)"
        ).fetchall()
    }

    if not columns:
        raise RuntimeError(
            "gene_compound_links table does not exist."
        )

    for column, definition in V3_LINK_COLUMNS:
        if column not in columns:
            conn.execute(
                f"ALTER TABLE gene_compound_links "
                f"ADD COLUMN {column} {definition}"
            )


def add_gene_compound_relationship(
    gene_symbol,
    compound_name,
    relationship_type,
    evidence_source,
    evidence_type,
    evidence_notes=None,
    pubmed_id=None,
    doi=None,
    source_url=None,
    proof_level=None,
    aging_evidence=None,
    activity_value=None,
    limitations_text=None,
    chembl_assay_id=None
):
    required = {
        "gene_symbol": gene_symbol,
        "compound_name": compound_name,
        "relationship_type": relationship_type,
        "evidence_source": evidence_source,
        "evidence_type": evidence_type
    }

    for field, value in required.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} is required.")

    if evidence_notes is not None and not isinstance(evidence_notes, str):
        raise ValueError("Evidence notes must be text.")

    if pubmed_id is not None and not isinstance(pubmed_id, str):
        raise ValueError("PubMed ID must be text.")

    if doi is not None and not isinstance(doi, str):
        raise ValueError("DOI must be text.")

    # V3 optional fields: text or None only, never invented values.
    for _field, _value in (
        ("source_url", source_url),
        ("proof_level", proof_level),
        ("aging_evidence", aging_evidence),
        ("activity_value", activity_value),
        ("limitations_text", limitations_text),
        ("chembl_assay_id", chembl_assay_id),
    ):
        if _value is not None and not isinstance(_value, str):
            raise ValueError(f"{_field} must be text.")

    if proof_level is not None and proof_level.strip() not in (
        "verified_from_source",
        "source_claim_unverified",
    ):
        raise ValueError(
            "proof_level must be 'verified_from_source' or "
            "'source_claim_unverified'."
        )

    gene_symbol = gene_symbol.strip()
    compound_name = compound_name.strip()
    relationship_type = relationship_type.strip()
    evidence_source = evidence_source.strip()
    evidence_type = evidence_type.strip()

    evidence_notes = (
        evidence_notes.strip() or None
        if evidence_notes is not None
        else None
    )

    pubmed_id = (
        pubmed_id.strip() or None
        if pubmed_id is not None
        else None
    )

    doi = (
        doi.strip() or None
        if doi is not None
        else None
    )

    # V3 optional fields: strip, or None when blank. Blank stays blank.
    source_url = (
        source_url.strip() or None
        if source_url is not None
        else None
    )
    proof_level = (
        proof_level.strip() or None
        if proof_level is not None
        else None
    )
    aging_evidence = (
        aging_evidence.strip() or None
        if aging_evidence is not None
        else None
    )
    activity_value = (
        activity_value.strip() or None
        if activity_value is not None
        else None
    )
    limitations_text = (
        limitations_text.strip() or None
        if limitations_text is not None
        else None
    )
    chembl_assay_id = (
        chembl_assay_id.strip() or None
        if chembl_assay_id is not None
        else None
    )

    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        ensure_review_status_column(conn)
        ensure_v3_link_columns(conn)

        gene = conn.execute("""
            SELECT gene_id, gene_symbol
            FROM genes
            WHERE LOWER(TRIM(gene_symbol)) = LOWER(?)
            LIMIT 1
        """, (gene_symbol,)).fetchone()

        if not gene:
            raise ValueError(f"Gene '{gene_symbol}' not found.")

        compound = conn.execute("""
            SELECT compound_id, compound_name
            FROM compounds
            WHERE LOWER(TRIM(compound_name)) = LOWER(?)
            LIMIT 1
        """, (compound_name,)).fetchone()

        if not compound:
            raise ValueError(f"Compound '{compound_name}' not found.")

        # Check for an existing relationship.
        existing_link = conn.execute("""
            SELECT link_id, review_status
            FROM gene_compound_links
            WHERE gene_id = ?
              AND compound_id = ?
              AND LOWER(TRIM(relationship_type)) =
                  LOWER(TRIM(?))
            LIMIT 1
        """, (
            gene["gene_id"],
            compound["compound_id"],
            relationship_type
        )).fetchone()

        if existing_link:
            conn.rollback()

            return {
                "status": "duplicate",
                "message": (
                    "This gene-compound relationship already exists. "
                    "The existing record was not modified."
                ),
                "link_id": existing_link["link_id"],
                "review_status": (
                    existing_link["review_status"] or "pending"
                ),
                "gene": gene["gene_symbol"],
                "compound": compound["compound_name"]
            }

        # Check whether this publication is already recorded
        # for the same gene and compound.
        publication_conditions = []
        publication_values = []

        if pubmed_id:
            publication_conditions.append("""
                (
                    pubmed_id IS NOT NULL
                    AND LOWER(TRIM(pubmed_id)) = LOWER(?)
                )
            """)
            publication_values.append(pubmed_id)

        if doi:
            publication_conditions.append("""
                (
                    doi IS NOT NULL
                    AND LOWER(TRIM(doi)) = LOWER(?)
                )
            """)
            publication_values.append(doi)

        if publication_conditions:
            publication_query = f"""
                SELECT link_id, review_status, pubmed_id, doi
                FROM gene_compound_links
                WHERE gene_id = ?
                  AND compound_id = ?
                  AND (
                      {" OR ".join(publication_conditions)}
                  )
                LIMIT 1
            """

            publication_values = [
                gene["gene_id"],
                compound["compound_id"]
            ] + publication_values

            existing_publication = conn.execute(
                publication_query,
                publication_values
            ).fetchone()

            if existing_publication:
                conn.rollback()

                return {
                    "status": "duplicate",
                    "message": (
                        "This publication is already recorded "
                        "for this gene and compound. "
                        "The existing record was not modified."
                    ),
                    "link_id": existing_publication["link_id"],
                    "review_status": (
                        existing_publication["review_status"]
                        or "pending"
                    ),
                    "gene": gene["gene_symbol"],
                    "compound": compound["compound_name"]
                }

        # Insert a genuinely new relationship as pending.
        cursor = conn.execute("""
            INSERT INTO gene_compound_links (
                gene_id,
                compound_id,
                relationship_type,
                evidence_source,
                evidence_notes,
                evidence_type,
                pubmed_id,
                doi,
                source_url,
                proof_level,
                aging_evidence,
                activity_value,
                limitations_text,
                chembl_assay_id,
                review_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending')
        """, (
            gene["gene_id"],
            compound["compound_id"],
            relationship_type,
            evidence_source,
            evidence_notes,
            evidence_type,
            pubmed_id,
            doi,
            source_url,
            proof_level,
            aging_evidence,
            activity_value,
            limitations_text,
            chembl_assay_id
        ))

        link_id = cursor.lastrowid

        conn.commit()

        return {
            "status": "success",
            "review_status": "pending",
            "message": (
                "New gene-compound relationship saved "
                "and is awaiting review."
            ),
            "link_id": link_id,
            "updated_records": 0,
            "gene": gene["gene_symbol"],
            "compound": compound["compound_name"]
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_gene_compound_relationships(
    gene_symbol,
    review_status=None
):
    if not isinstance(gene_symbol, str) or not gene_symbol.strip():
        raise ValueError("Gene symbol is required.")

    gene_symbol = gene_symbol.strip()
    review_status = _validate_review_status(review_status)

    conn = get_connection()

    try:
        ensure_review_status_column(conn)
        ensure_v3_link_columns(conn)

        query = """
            SELECT
                g.gene_symbol,
                c.compound_id,
                c.compound_name,
                l.link_id,
                l.relationship_type,
                l.evidence_source,
                l.evidence_type,
                l.evidence_notes,
                l.pubmed_id,
                l.doi,
                l.source_url,
                l.proof_level,
                l.aging_evidence,
                l.activity_value,
                l.limitations_text,
                l.chembl_assay_id,
                COALESCE(l.review_status, 'pending') AS review_status
            FROM gene_compound_links l
            JOIN genes g ON g.gene_id = l.gene_id
            JOIN compounds c ON c.compound_id = l.compound_id
            WHERE LOWER(TRIM(g.gene_symbol)) = LOWER(?)
        """

        params = [gene_symbol]

        if review_status:
            query += """
                AND COALESCE(l.review_status, 'pending') = ?
            """
            params.append(review_status)

        query += """
            ORDER BY c.compound_name COLLATE NOCASE
        """

        rows = conn.execute(query, params).fetchall()

        return {
            "status": "success",
            "gene_symbol": gene_symbol,
            "review_status_filter": review_status or "all",
            "total_relationships": len(rows),
            "relationships": [dict(row) for row in rows]
        }

    finally:
        conn.close()



def get_compound_gene_relationships(
    compound_name,
    review_status=None
):
    if not isinstance(compound_name, str) or not compound_name.strip():
        raise ValueError("Compound name is required.")

    compound_name = compound_name.strip()
    review_status = _validate_review_status(review_status)

    conn = get_connection()

    try:
        ensure_review_status_column(conn)
        ensure_v3_link_columns(conn)

        compound = conn.execute("""
            SELECT compound_id, compound_name
            FROM compounds
            WHERE LOWER(TRIM(compound_name)) = LOWER(?)
            LIMIT 1
        """, (compound_name,)).fetchone()

        if not compound:
            raise ValueError(
                f"Compound '{compound_name}' not found."
            )

        query = """
            SELECT
                c.compound_name,
                g.gene_id,
                g.gene_symbol,
                l.link_id,
                l.relationship_type,
                l.evidence_source,
                l.evidence_type,
                l.evidence_notes,
                l.pubmed_id,
                l.doi,
                l.source_url,
                l.proof_level,
                l.aging_evidence,
                l.activity_value,
                l.limitations_text,
                l.chembl_assay_id,
                COALESCE(l.review_status, 'pending') AS review_status
            FROM gene_compound_links l
            JOIN compounds c ON c.compound_id = l.compound_id
            JOIN genes g ON g.gene_id = l.gene_id
            WHERE l.compound_id = ?
        """

        params = [compound["compound_id"]]

        if review_status:
            query += """
                AND COALESCE(l.review_status, 'pending') = ?
            """
            params.append(review_status)

        query += """
            ORDER BY g.gene_symbol COLLATE NOCASE
        """

        rows = conn.execute(query, params).fetchall()

        return {
            "status": "success",
            "compound_name": compound["compound_name"],
            "review_status_filter": review_status or "all",
            "total_relationships": len(rows),
            "relationships": [dict(row) for row in rows]
        }

    finally:
        conn.close()


def _validate_review_status(review_status):
    if review_status is None:
        return None

    if not isinstance(review_status, str):
        raise ValueError("Review status must be text.")

    review_status = review_status.strip().lower()

    if review_status not in VALID_REVIEW_STATUSES:
        raise ValueError(
            "Invalid review status. "
            "Use pending, approved or rejected."
        )

    return review_status