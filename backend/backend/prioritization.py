import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"


def _build_compound_score(item):
    score = 0
    reasons = []

    if item.get("evidence_source"):
        score += 15
        reasons.append("Compound evidence source recorded")

    if item.get("evidence_notes"):
        score += 15
        reasons.append("Compound evidence notes available")

    if item.get("relationship_type"):
        score += 10
        reasons.append("Compound relationship recorded")

    if item.get("evidence_type"):
        score += 20
        reasons.append("Compound research evidence type recorded")

    item["evidence_completeness_score"] = score
    item["score_out_of"] = 60
    item["score_reasons"] = reasons

    item["score_type"] = (
        "Evidence metadata completeness, not scientific "
        "quality, clinical effectiveness, or drug efficacy"
    )

    item["support_status"] = (
        "Approved relationship with matching approved research evidence"
    )

    return item


def _build_pending_compound_score(item):
    """Score a pending link with the same completeness scorer.

    The score is metadata completeness only (max 60), exactly as for
    approved links. The support_status is then replaced so a pending
    record can never be read as approved.
    """
    item = _build_compound_score(item)
    item["support_status"] = "Pending — under review, not approved"
    item["pending_note"] = (
        "Pending relationship. It has not been approved, and it does "
        "not establish a validated protein target, clinical "
        "effectiveness, or anti-aging benefit."
    )
    return item


def prioritize_compounds(gene_symbol: str):
    gene_symbol = (gene_symbol or "").strip()

    if not gene_symbol:
        raise ValueError("Gene symbol is required.")

    conn = sqlite3.connect(str(DB_PATH), timeout=30)
    conn.row_factory = sqlite3.Row

    try:


        gene = conn.execute(
            """
            SELECT gene_id, gene_symbol, gene_name
            FROM genes
            WHERE gene_symbol = ? COLLATE NOCASE
            """,
            (gene_symbol,)
        ).fetchone()

        if not gene:
            conn.commit()

            return {
                "status": "not_found",
                "gene_symbol": gene_symbol,
                "message": "Gene not found.",
                "proteins": [],
                "total_proteins": 0,
                "research_evidence_summary": {
                    "total_papers": 0,
                    "approved_papers": 0,
                    "pending_papers": 0,
                    "rejected_papers": 0
                },
                "gene_research_evidence_types": [],
                "relationship_summary": {
                    "total": 0,
                    "approved": 0,
                    "pending": 0,
                    "rejected": 0
                },
                "compounds": [],
                "total_compounds": 0
            }

        # -------------------------------------------------
        # 1. Gene-associated proteins
        # -------------------------------------------------

        protein_rows = conn.execute(
            """
            SELECT
                p.*,
                gp.relationship_type AS gene_protein_relationship_type,
                gp.evidence_source AS gene_protein_evidence_source
            FROM gene_proteins gp
            JOIN proteins p
                ON p.protein_id = gp.protein_id
            WHERE gp.gene_id = ?
            ORDER BY p.protein_id
            """,
            (gene["gene_id"],)
        ).fetchall()

        proteins = [
            dict(row)
            for row in protein_rows
        ]

        # -------------------------------------------------
        # 2. Research evidence summary
        # -------------------------------------------------

        research_summary = conn.execute(
            """
            SELECT
                COUNT(*) AS total,
                SUM(
                    CASE WHEN review_status = 'approved'
                    THEN 1 ELSE 0 END
                ) AS approved,
                SUM(
                    CASE WHEN review_status = 'pending'
                    THEN 1 ELSE 0 END
                ) AS pending,
                SUM(
                    CASE WHEN review_status = 'rejected'
                    THEN 1 ELSE 0 END
                ) AS rejected
            FROM research_evidence
            WHERE gene_symbol = ? COLLATE NOCASE
            """,
            (gene["gene_symbol"],)
        ).fetchone()

        approved_rows = conn.execute(
            """
            SELECT DISTINCT evidence_type
            FROM research_evidence
            WHERE gene_symbol = ? COLLATE NOCASE
              AND review_status = 'approved'
              AND evidence_type IS NOT NULL
              AND TRIM(evidence_type) != ''
            ORDER BY evidence_type
            """,
            (gene["gene_symbol"],)
        ).fetchall()

        gene_evidence_types = [
            row["evidence_type"]
            for row in approved_rows
        ]

        # -------------------------------------------------
        # 3. Gene-compound relationship summary
        # -------------------------------------------------

        relationship_summary = conn.execute(
            """
            SELECT
                COUNT(*) AS total,
                SUM(
                    CASE WHEN review_status = 'approved'
                    THEN 1 ELSE 0 END
                ) AS approved,
                SUM(
                    CASE WHEN review_status = 'pending'
                    THEN 1 ELSE 0 END
                ) AS pending,
                SUM(
                    CASE WHEN review_status = 'rejected'
                    THEN 1 ELSE 0 END
                ) AS rejected
            FROM gene_compound_links
            WHERE gene_id = ?
            """,
            (gene["gene_id"],)
        ).fetchone()

        # -------------------------------------------------
        # 4. Approved compound relationships
        # -------------------------------------------------
        rows = conn.execute(
            """
            SELECT
                c.compound_id,
                c.compound_name,
                c.compound_type,
                c.description,
                l.link_id,
                l.relationship_type,
                l.evidence_source,
                l.evidence_notes,
                l.evidence_type,
                l.pubmed_id,
                l.doi,
                l.review_status
            FROM gene_compound_links l
            JOIN compounds c
                ON c.compound_id = l.compound_id
            WHERE l.gene_id = ?
              AND l.review_status = 'approved'
              AND EXISTS (
                  SELECT 1
                  FROM research_evidence re
                  WHERE re.gene_symbol = ? COLLATE NOCASE
                    AND re.review_status = 'approved'
                    AND (
                        (
                            l.pubmed_id IS NOT NULL
                            AND TRIM(l.pubmed_id) != ''
                            AND re.pubmed_id IS NOT NULL
                            AND LOWER(TRIM(l.pubmed_id)) =
                                LOWER(TRIM(re.pubmed_id))
                        )
                        OR
                        (
                            l.doi IS NOT NULL
                            AND TRIM(l.doi) != ''
                            AND re.doi IS NOT NULL
                            AND LOWER(TRIM(l.doi)) =
                                LOWER(TRIM(re.doi))
                        )
                    )
              )
            ORDER BY c.compound_name COLLATE NOCASE
            """,
            (
                gene["gene_id"],
                gene["gene_symbol"]
            )
        ).fetchall()

        # -------------------------------------------------
        # 4b. Pending compound relationships (NEW — V3, 2026-12-04)
        # Same query shape as section 4, except:
        #   * review_status = 'pending' instead of 'approved', and
        #   * NO requirement for matching approved research_evidence.
        # Pending does not establish validity. The approved list in
        # section 4 is untouched by this section.
        # -------------------------------------------------

        _v3_columns = [
            column
            for column in (
                "source_url",
                "proof_level",
                "aging_evidence",
                "activity_value",
                "limitations_text",
                "chembl_assay_id",
            )
            if column
            in {
                row[1]
                for row in conn.execute(
                    "PRAGMA table_info(gene_compound_links)"
                ).fetchall()
            }
        ]
        _pending_select = ", ".join(
            [
                "c.compound_id",
                "c.compound_name",
                "c.compound_type",
                "c.description",
                "l.link_id",
                "l.relationship_type",
                "l.evidence_source",
                "l.evidence_notes",
                "l.evidence_type",
                "l.pubmed_id",
                "l.doi",
                "l.review_status",
            ]
            + [f"l.{column}" for column in _v3_columns]
        )
        pending_rows = conn.execute(
            f"""
            SELECT {_pending_select}
            FROM gene_compound_links l
            JOIN compounds c
                ON c.compound_id = l.compound_id
            WHERE l.gene_id = ?
              AND l.review_status = 'pending'
            ORDER BY c.compound_name COLLATE NOCASE
            """,
            (gene["gene_id"],),
        ).fetchall()

        pending_results = []
        for row in pending_rows:
            pending_item = dict(row)
            for column in (
                "source_url",
                "proof_level",
                "aging_evidence",
                "activity_value",
                "limitations_text",
                "chembl_assay_id",
            ):
                pending_item.setdefault(column, None)
            pending_item = _build_pending_compound_score(pending_item)
            pending_results.append(pending_item)

        pending_results.sort(
            key=lambda item: (
                -item["evidence_completeness_score"],
                (item["compound_name"] or "").lower(),
            )
        )

        for rank, pending_item in enumerate(pending_results, start=1):
            pending_item["rank"] = rank

        # -------------------------------------------------
        # 5. Evidence completeness scoring
        # -------------------------------------------------

        results = []

        for row in rows:
            item = dict(row)
            item = _build_compound_score(item)
            results.append(item)

        results.sort(
            key=lambda item: (
                -item["evidence_completeness_score"],
                (item["compound_name"] or "").lower()
            )
        )

        for rank, item in enumerate(results, start=1):
            item["rank"] = rank

        conn.commit()

        return {
            "status": "success",

            "gene": dict(gene),

            "proteins": proteins,
            "total_proteins": len(proteins),

            "research_evidence_summary": {
                "total_papers": research_summary["total"] or 0,
                "approved_papers": research_summary["approved"] or 0,
                "pending_papers": research_summary["pending"] or 0,
                "rejected_papers": research_summary["rejected"] or 0
            },

            "gene_research_evidence_types": gene_evidence_types,

            "relationship_summary": {
                "total": relationship_summary["total"] or 0,
                "approved": relationship_summary["approved"] or 0,
                "pending": relationship_summary["pending"] or 0,
                "rejected": relationship_summary["rejected"] or 0
            },

            "total_compounds": len(results),

            "pending_compounds": pending_results,

            "total_pending_compounds": len(pending_results),

            "pending_note": (
                "Pending compounds are under review and are listed "
                "separately from approved compounds. A pending record "
                "does not establish a validated protein target, "
                "clinical effectiveness, or anti-aging benefit. "
                "Uncertain records (proof_level "
                "'source_claim_unverified') need manual review before "
                "any approval."
            ),

            "scoring_method": (
                "Scores measure completeness of compound-specific "
                "evidence metadata. Evidence source = 15, "
                "evidence notes = 15, relationship type = 10, "
                "evidence type = 20. Maximum score = 60. "
                "Only approved compound links matching approved "
                "research evidence by PubMed ID or DOI are included. "
                "The score does not measure scientific quality, "
                "clinical effectiveness, or drug efficacy."
            ),

            "important_note": (
                "Both the compound relationship and matching "
                "research evidence must be approved before the "
                "compound is included. Manual approval does not "
                "guarantee scientific validity, safety, or "
                "treatment effectiveness. Protein records are "
                "gene-associated information and do not independently "
                "establish compound effectiveness."
            ),

            "compounds": results
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()