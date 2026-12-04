import sqlite3
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query

from backend.prioritization import prioritize_compounds

router = APIRouter(tags=["Gene Rankings"])

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"


def get_connection():
    connection = sqlite3.connect(
        str(DB_PATH),
        timeout=30
    )
    connection.row_factory = sqlite3.Row
    return connection


def get_gene_details(connection, symbol):
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM genes
        WHERE UPPER(gene_symbol) = UPPER(?)
        LIMIT 1
        """,
        (symbol,)
    )

    gene_row = cursor.fetchone()

    if gene_row is None:
        return {
            "gene": None,
            "proteins": [],
            "uniprot_accessions": [],
            "approved_compounds": [],
            "pending_compounds": [],
            "rejected_compounds": []
        }

    gene = dict(gene_row)
    gene_id = gene["gene_id"]

    cursor.execute(
        """
        SELECT
            p.*,
            gp.relationship_type AS relationship_type,
            gp.evidence_source AS evidence_source
        FROM proteins p
        JOIN gene_proteins gp
            ON p.protein_id = gp.protein_id
        WHERE gp.gene_id = ?
        ORDER BY p.accession
        """,
        (gene_id,)
    )

    proteins = [
        dict(row)
        for row in cursor.fetchall()
    ]

    uniprot_accessions = sorted({
        protein["accession"]
        for protein in proteins
        if protein.get("accession")
    })

    cursor.execute(
        """
        SELECT
            c.*,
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
            ON l.compound_id = c.compound_id
        WHERE l.gene_id = ?
        ORDER BY c.compound_name COLLATE NOCASE
        """,
        (gene_id,)
    )

    compound_rows = [
        dict(row)
        for row in cursor.fetchall()
    ]

    approved_compounds = [
        item for item in compound_rows
        if item.get("review_status") == "approved"
    ]

    pending_compounds = [
        item for item in compound_rows
        if item.get("review_status") == "pending"
    ]

    rejected_compounds = [
        item for item in compound_rows
        if item.get("review_status") == "rejected"
    ]

    return {
        "gene": gene,
        "proteins": proteins,
        "uniprot_accessions": uniprot_accessions,
        "approved_compounds": approved_compounds,
        "pending_compounds": pending_compounds,
        "rejected_compounds": rejected_compounds
    }


def get_aging_evidence(connection, symbol):
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            evidence_type,
            pubmed_id,
            doi,
            review_status
        FROM research_evidence
        WHERE UPPER(gene_symbol) = UPPER(?)
        ORDER BY evidence_type
        """,
        (symbol,)
    )

    records = [
        dict(row)
        for row in cursor.fetchall()
    ]

    approved = [
        item for item in records
        if item.get("review_status") == "approved"
    ]

    pending = [
        item for item in records
        if item.get("review_status") == "pending"
    ]

    rejected = [
        item for item in records
        if item.get("review_status") == "rejected"
    ]

    invalid = [
        item for item in records
        if item.get("review_status")
        not in {"approved", "pending", "rejected"}
    ]

    return {
        "total_records": len(records),
        "approved_records": len(approved),
        "pending_records": len(pending),
        "rejected_records": len(rejected),
        "invalid_status_records": len(invalid),

        "approved_evidence_types": sorted({
            item["evidence_type"]
            for item in approved
            if item.get("evidence_type")
        }),

        "research_records": records
    }


def build_ranking_response(
    connection,
    ranking,
    include_prioritization=False
):
    symbol = ranking["symbol"]

    details = get_gene_details(
        connection,
        symbol
    )

    aging_evidence = get_aging_evidence(
        connection,
        symbol
    )

    approved_compounds = details["approved_compounds"]
    pending_compounds = details["pending_compounds"]
    rejected_compounds = details["rejected_compounds"]

    response = {
        "rank": ranking.get("rank"),
        "symbol": symbol,

        "statistical_results": {
            "spearman_correlation": ranking.get(
                "spearman_correlation"
            ),
            "p_value": ranking.get("p_value"),
            "adjusted_p_value": ranking.get(
                "adjusted_p_value"
            ),
            "significance": ranking.get("significance"),
            "age_association": ranking.get("age_association"),
            "evidence_status": ranking.get("evidence_status")
        },

        "accession_information": {
            "refseq_accession": ranking.get(
                "protein_accession"
            ),
            "uniprot_accessions": details[
                "uniprot_accessions"
            ]
        },

        "gene_details": details["gene"],
        "proteins": details["proteins"],

        "aging_evidence": aging_evidence,

        "related_compounds": {
            "total_compounds": (
                len(approved_compounds)
                + len(pending_compounds)
                + len(rejected_compounds)
            ),

            "approved_count": len(approved_compounds),
            "pending_count": len(pending_compounds),
            "rejected_count": len(rejected_compounds),

            "approved_compounds": approved_compounds,
            "pending_compounds": pending_compounds,
            "rejected_compounds": rejected_compounds
        }
    }

    if include_prioritization:
        response["compound_prioritization"] = (
            prioritize_compounds(symbol)
        )

    return response


@router.get("/gene-rankings")
def get_gene_rankings(
    limit: int = Query(default=100, ge=1, le=100),
    significance: str | None = None
):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        if significance:
            cursor.execute(
                """
                SELECT *
                FROM gene_rankings
                WHERE significance = ?
                ORDER BY rank ASC
                LIMIT ?
                """,
                (significance, limit)
            )
        else:
            cursor.execute(
                """
                SELECT *
                FROM gene_rankings
                ORDER BY rank ASC
                LIMIT ?
                """,
                (limit,)
            )

        rankings = [
            dict(row)
            for row in cursor.fetchall()
        ]

        results = [
            build_ranking_response(
                connection,
                ranking
            )
            for ranking in rankings
        ]

        return {
            "status": "success",
            "total_returned": len(results),
            "ranked_genes": results
        }

    except sqlite3.Error as error:
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(error)}"
        )

    finally:
        connection.close()


@router.get("/gene-rankings/{symbol}")
def get_gene_ranking(symbol: str):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT *
            FROM gene_rankings
            WHERE UPPER(symbol) = UPPER(?)
            """,
            (symbol,)
        )

        row = cursor.fetchone()

        if row is None:
            raise HTTPException(
                status_code=404,
                detail=f"Ranking not found for gene: {symbol}"
            )

        ranking = dict(row)

        result = build_ranking_response(
            connection,
            ranking,
            include_prioritization=True
        )

        return {
            "status": "success",
            "gene_ranking": result
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Gene ranking retrieval failed: {str(error)}"
        )

    finally:
        connection.close()


@router.get(
    "/gene-rankings/{symbol}/compound-prioritization"
)
def get_compound_prioritization(symbol: str):
    try:
        result = prioritize_compounds(symbol)

        if result.get("status") == "not_found":
            raise HTTPException(
                status_code=404,
                detail=f"Gene not found: {symbol}"
            )

        return {
            "status": "success",
            "gene_symbol": symbol.upper(),
            "compound_prioritization": result
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Compound prioritization failed: {str(error)}"
        )