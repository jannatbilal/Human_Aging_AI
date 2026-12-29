import psycopg
from backend.auth import require_admin, require_reviewer
from backend.db import get_connection, table_columns, insert_returning_id
from pathlib import Path
from typing import Optional

import requests
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel

from backend.prioritization import prioritize_compounds
from backend.pubmed_importer import import_pubmed
from backend.bulk_pubmed_importer import (
    bulk_import_pubmed,
    setup_history_table,
    save_import_history,
)

from backend.evidence_review import (
    setup_review_system,
    review_evidence,
    get_review_records,
)

from backend.evidence_manager import setup_compound_evidence

from backend.protein_manager import (
    setup_protein_database,
    get_all_proteins,
    get_proteins_for_gene,
)

from backend.protein_importer import import_proteins_for_gene
from backend.bulk_protein_importer import bulk_import_proteins

from backend.auth_routes import router as auth_router
from backend.compound_routes import router as compound_router
from backend.review_routes import router as review_router
from backend.ranking_routes import router as ranking_router
from backend.chat_routes import router as chat_router

from backend.gene_compound_manager import add_gene_compound_relationship


app = FastAPI(
    title="Aging Gene and Compound Platform",
    description="Backend API for Aging Research",
    version="1.2.0",
)

app.include_router(auth_router)
app.include_router(compound_router)
app.include_router(review_router)
app.include_router(ranking_router)
app.include_router(chat_router)


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"


# --------------------------------------------------
# DATABASE FUNCTIONS
# --------------------------------------------------

# get_connection comes from backend.db, which reads DATABASE_URL.
# PostgreSQL enforces foreign keys always, so the old PRAGMA is gone.


def fetch_all(query, params=()):
    conn = get_connection()
    try:
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def fetch_one(query, params=()):
    conn = get_connection()
    try:
        row = conn.execute(query, params).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def execute_query(query, params=()):
    conn = get_connection()
    try:
        cursor = conn.execute(query, params)
        # An INSERT only hands back an id if it ends with RETURNING, so the
        # row is read before the commit and treated as optional.
        row = cursor.fetchone() if cursor.description else None
        conn.commit()
        if not row:
            return None
        return row[list(row.keys())[0]] if isinstance(row, dict) else row[0]
    except psycopg.IntegrityError as exc:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(exc))
    finally:
        conn.close()


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def find_gene(gene_symbol: str):
    """Search for a gene in master and candidate tables."""

    gene = fetch_one(
        """
        SELECT *
        FROM genes
        WHERE LOWER(gene_symbol) = LOWER(%s)
        """,
        (gene_symbol,),
    )

    candidate = fetch_one(
        """
        SELECT *
        FROM gene_candidates
        WHERE LOWER(symbol) = LOWER(%s)
        """,
        (gene_symbol,),
    )

    return gene, candidate


def get_actual_symbol(gene, candidate, requested_symbol):
    if gene:
        return gene["gene_symbol"]

    if candidate:
        return candidate["symbol"]

    return requested_symbol


def add_compound_evidence_score(compounds):
    """
    Calculate evidence metadata completeness.

    This score measures recorded information only.
    It does not measure scientific quality or drug effectiveness.
    """

    for compound in compounds:
        score = 0
        reasons = []

        if compound.get("evidence_source"):
            score += 15
            reasons.append("Evidence source recorded")

        if compound.get("evidence_notes"):
            score += 15
            reasons.append("Evidence notes available")

        if compound.get("relationship_type"):
            score += 10
            reasons.append("Relationship type recorded")

        if compound.get("evidence_type"):
            score += 20
            reasons.append("Research evidence type recorded")

        compound["evidence_completeness_score"] = score
        compound["score_out_of"] = 60
        compound["score_reasons"] = reasons
        compound["score_type"] = (
            "Evidence metadata completeness, not scientific "
            "quality, clinical effectiveness, or drug efficacy"
        )

    compounds.sort(
        key=lambda item: item["evidence_completeness_score"],
        reverse=True,
    )

    for rank, compound in enumerate(compounds, start=1):
        compound["rank"] = rank

    return compounds


# --------------------------------------------------
# INPUT MODELS
# --------------------------------------------------

class CompoundInput(BaseModel):
    compound_name: str
    compound_id_external: Optional[str] = None
    compound_type: Optional[str] = None
    description: Optional[str] = None
    molecular_formula: Optional[str] = None
    molecular_weight: Optional[float] = None
    iupac_name: Optional[str] = None

class GeneCompoundLinkInput(BaseModel):
    gene_id: int
    compound_id: int
    relationship_type: str
    evidence_source: str
    evidence_notes: Optional[str] = None
    evidence_type: Optional[str] = None
    pubmed_id: Optional[str] = None
    doi: Optional[str] = None


class GeneCompoundRelationshipInput(BaseModel):
    gene_symbol: str
    compound_name: str
    relationship_type: str
    evidence_source: str
    evidence_type: Optional[str] = None
    evidence_notes: Optional[str] = None
    pubmed_id: Optional[str] = None
    doi: Optional[str] = None



# --------------------------------------------------
# HOME AND BASIC ENDPOINTS
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Aging Gene and Compound Prioritization Platform API",
        "status": "running",
        "version": "1.2.0",
        "docs": "/docs",
    }


@app.get("/genes")
def get_genes():
    return fetch_all("SELECT * FROM genes")


@app.get("/compounds")
def get_compounds():
    return fetch_all("SELECT * FROM compounds")


@app.get("/genes/search/{gene_symbol}")
def search_gene(gene_symbol: str):
    gene = fetch_one(
        """
        SELECT *
        FROM genes
        WHERE LOWER(gene_symbol) = LOWER(%s)
        """,
        (gene_symbol,),
    )

    if not gene:
        raise HTTPException(status_code=404, detail="Gene not found")

    return gene


@app.get("/genes/ensembl/{ensembl_id}")
def search_gene_by_ensembl(ensembl_id: str):
    gene = fetch_one(
        "SELECT * FROM genes WHERE ensembl_id = %s",
        (ensembl_id,),
    )

    if not gene:
        raise HTTPException(status_code=404, detail="Gene not found")

    return gene


# --------------------------------------------------
# COMPOUND ENDPOINTS
# --------------------------------------------------

@app.get("/compounds/search/{compound_name}")
def search_compound(compound_name: str):
    compound = fetch_one(
        """
        SELECT *
        FROM compounds
        WHERE compound_name LIKE %s
        """,
        (f"%{compound_name}%",),
    )

    if not compound:
        raise HTTPException(
            status_code=404,
            detail="Compound not found",
        )

    return compound


@app.post("/compounds", dependencies=[Depends(require_reviewer)])
def add_compound(compound: CompoundInput):
    name = compound.compound_name.strip()

    if not name:
        raise HTTPException(
            status_code=400,
            detail="Compound name is required",
        )

    existing = fetch_one(
        """
        SELECT *
        FROM compounds
        WHERE LOWER(compound_name) = LOWER(%s)
        """,
        (name,),
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="This compound already exists",
        )

    compound_id = execute_query(
        """
        INSERT INTO compounds (
            compound_name,
            compound_id_external,
            compound_type,
            description,
            molecular_formula,
            molecular_weight,
            iupac_name
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING compound_id
        """,
        (
            name,
            compound.compound_id_external,
            compound.compound_type,
            compound.description,
            compound.molecular_formula,
            compound.molecular_weight,
            compound.iupac_name,
        ),
    )

    return {
        "message": "Compound added successfully",
        "compound_id": compound_id,
    }


# --------------------------------------------------
# PUBCHEM INTEGRATION
# --------------------------------------------------

def fetch_pubchem_properties(compound_name: str):
    url = (
        "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"
        f"{requests.utils.quote(compound_name, safe='')}/property/"
        "MolecularFormula,MolecularWeight,IUPACName/JSON"
    )

    try:
        response = requests.get(url, timeout=15)
    except requests.RequestException as exc:
        raise HTTPException(
            status_code=502,
            detail=f"PubChem request failed: {exc}",
        )

    if response.status_code == 404:
        raise HTTPException(
            status_code=404,
            detail="Compound not found in PubChem",
        )

    if not response.ok:
        raise HTTPException(
            status_code=502,
            detail="PubChem service returned an error",
        )

    try:
        return response.json()["PropertyTable"]["Properties"][0]
    except (ValueError, KeyError, IndexError):
        raise HTTPException(
            status_code=502,
            detail="Unexpected response from PubChem",
        )


@app.get("/pubchem/{compound_name}")
def get_pubchem_compound(compound_name: str):
    return fetch_pubchem_properties(compound_name)


@app.post("/pubchem/{compound_name}/save", dependencies=[Depends(require_reviewer)])
def save_pubchem_compound(compound_name: str):
    prop = fetch_pubchem_properties(compound_name)
    name = prop.get("Title") or compound_name

    existing = fetch_one(
        """
        SELECT *
        FROM compounds
        WHERE LOWER(compound_name) = LOWER(%s)
        """,
        (name,),
    )

    if existing:
        return {
            "message": "Compound already exists",
            "compound": existing,
        }

    new_id = execute_query(
        """
        INSERT INTO compounds (
            compound_name,
            compound_id_external,
            compound_type,
            description,
            molecular_formula,
            molecular_weight,
            iupac_name
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING compound_id
        """,
        (
            name,
            str(prop.get("CID", "")),
            "PubChem",
            "Imported from PubChem",
            prop.get("MolecularFormula"),
            prop.get("MolecularWeight"),
            prop.get("IUPACName"),
        ),
    )

    return {
        "message": "Compound saved successfully",
        "compound_id": new_id,
        "pubchem_data": prop,
    }


# --------------------------------------------------
# GENE-COMPOUND RELATIONSHIPS
# --------------------------------------------------

@app.get("/gene-compound-links")
def get_gene_compound_links():
    return fetch_all(
        """
        SELECT
            l.*,
            g.gene_symbol,
            c.compound_name
        FROM gene_compound_links l
        LEFT JOIN genes g ON l.gene_id = g.gene_id
        LEFT JOIN compounds c ON l.compound_id = c.compound_id
        """
    )



@app.post("/gene-compound-links", dependencies=[Depends(require_reviewer)])
def add_gene_compound_link(link: GeneCompoundLinkInput):
    gene = fetch_one(
        """
        SELECT gene_symbol
        FROM genes
        WHERE gene_id = %s
        """,
        (link.gene_id,),
    )

    compound = fetch_one(
        """
        SELECT compound_name
        FROM compounds
        WHERE compound_id = %s
        """,
        (link.compound_id,),
    )

    if not gene:
        raise HTTPException(
            status_code=404,
            detail="Gene ID not found",
        )

    if not compound:
        raise HTTPException(
            status_code=404,
            detail="Compound ID not found",
        )

    try:
        result = add_gene_compound_relationship(
            gene_symbol=gene["gene_symbol"],
            compound_name=compound["compound_name"],
            relationship_type=link.relationship_type,
            evidence_source=link.evidence_source,
            evidence_type=link.evidence_type,
            evidence_notes=link.evidence_notes,
            pubmed_id=link.pubmed_id,
            doi=link.doi,
        )

        if result["status"] == "duplicate":
            raise HTTPException(
                status_code=409,
                detail=result["message"],
            )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


@app.post("/gene-compound-links/by-name", dependencies=[Depends(require_reviewer)])
def add_gene_compound_link_by_name(
    relationship: GeneCompoundRelationshipInput,
):
    try:
        result = add_gene_compound_relationship(
            gene_symbol=relationship.gene_symbol,
            compound_name=relationship.compound_name,
            relationship_type=relationship.relationship_type,
            evidence_source=relationship.evidence_source,
            evidence_type=relationship.evidence_type,
            evidence_notes=relationship.evidence_notes,
            pubmed_id=relationship.pubmed_id,
            doi=relationship.doi,
        )

        if result["status"] == "duplicate":
            raise HTTPException(
                status_code=409,
                detail=result["message"],
            )

        return result

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not save gene-compound relationship.",
        )


# --------------------------------------------------
# RESEARCH EVIDENCE
# --------------------------------------------------

@app.get("/research-evidence")
def get_research_evidence():
    return fetch_all("SELECT * FROM research_evidence")


@app.get("/genes/{gene_symbol}/research-evidence")
def get_gene_research_evidence(gene_symbol: str):
    gene, candidate = find_gene(gene_symbol)

    if not gene and not candidate:
        raise HTTPException(
            status_code=404,
            detail="Gene not found",
        )

    actual_symbol = get_actual_symbol(
        gene,
        candidate,
        gene_symbol,
    )

    evidence = fetch_all(
        """
        SELECT *
        FROM research_evidence
        WHERE LOWER(gene_symbol) = LOWER(%s)
        ORDER BY publication_year DESC
        """,
        (actual_symbol,),
    )

    return {
        "gene_symbol": actual_symbol,
        "total_research_records": len(evidence),
        "research_evidence": evidence,
    }


@app.get("/genes/{gene_symbol}/research-summary")
def get_gene_research_summary(gene_symbol: str):
    gene, candidate = find_gene(gene_symbol)

    if not gene and not candidate:
        raise HTTPException(
            status_code=404,
            detail="Gene not found",
        )

    actual_symbol = get_actual_symbol(
        gene,
        candidate,
        gene_symbol,
    )

    evidence = fetch_all(
        """
        SELECT *
        FROM research_evidence
        WHERE LOWER(gene_symbol) = LOWER(%s)
        ORDER BY publication_year DESC
        """,
        (actual_symbol,),
    )

    return {
        "gene_symbol": actual_symbol,
        "gene_source": "genes" if gene else "gene_candidates",
        "gene": gene if gene else candidate,
        "total_research_records": len(evidence),
        "research_evidence": evidence,
    }


@app.get("/genes/{gene_symbol}/evidence-statistics")
def get_evidence_statistics(gene_symbol: str):
    gene, candidate = find_gene(gene_symbol)

    if not gene and not candidate:
        raise HTTPException(
            status_code=404,
            detail="Gene not found",
        )

    actual_symbol = get_actual_symbol(
        gene,
        candidate,
        gene_symbol,
    )

    total = fetch_one(
        """
        SELECT COUNT(*) AS total
        FROM research_evidence
        WHERE LOWER(gene_symbol) = LOWER(%s)
        """,
        (actual_symbol,),
    )

    years = fetch_all(
        """
        SELECT
            publication_year,
            COUNT(*) AS total
        FROM research_evidence
        WHERE LOWER(gene_symbol) = LOWER(%s)
        GROUP BY publication_year
        ORDER BY publication_year
        """,
        (actual_symbol,),
    )

    return {
        "gene_symbol": actual_symbol,
        "total_evidence_records": total["total"],
        "records_by_year": years,
    }


# --------------------------------------------------
# PRIORITIZED COMPOUNDS
# --------------------------------------------------

@app.get("/genes/{gene_symbol}/prioritized-compounds")
def get_prioritized_compounds(gene_symbol: str):
    gene, candidate = find_gene(gene_symbol)

    if not gene and not candidate:
        raise HTTPException(
            status_code=404,
            detail="Gene not found in database",
        )

    actual_symbol = get_actual_symbol(
        gene,
        candidate,
        gene_symbol,
    )

    compounds = []

    if gene:
        prioritization_result = prioritize_compounds(actual_symbol)
        compounds = prioritization_result.get("compounds", [])

    return {
        "gene_symbol": actual_symbol,
        "gene_found": True,
        "gene_source": "genes" if gene else "gene_candidates",
        "total_linked_compounds": len(compounds),
        "ranking_method": (
            "Evidence metadata completeness: source 15, notes 15, "
            "relationship 10, evidence type 20. Maximum 60."
        ),
        "compounds": compounds,
        "note": (
            "No compound links are registered for this gene yet."
            if not compounds
            else
            "Scores represent recorded evidence metadata only. "
            "They do not establish scientific validity, clinical "
            "effectiveness, or anti-aging benefits."
        ),
    }


# --------------------------------------------------
# COMPOUND COMPARISON AND RANKING
# --------------------------------------------------

@app.get("/genes/{gene_symbol}/compound-comparison")
def compare_gene_compounds(gene_symbol: str):
    gene, candidate = find_gene(gene_symbol)

    if not gene and not candidate:
        raise HTTPException(
            status_code=404,
            detail="Gene not found",
        )

    actual_symbol = get_actual_symbol(
        gene,
        candidate,
        gene_symbol,
    )

    compounds = []

    if gene:
        compounds = fetch_all(
            """
            SELECT
                c.compound_id,
                c.compound_name,
                c.compound_type,
                c.description,
                c.molecular_formula,
                c.molecular_weight,
                l.relationship_type,
                l.evidence_source,
                l.evidence_notes,
                l.evidence_type,
                l.pubmed_id,
                l.doi
            FROM gene_compound_links l
            JOIN genes g ON l.gene_id = g.gene_id
            JOIN compounds c ON l.compound_id = c.compound_id
            WHERE LOWER(g.gene_symbol) = LOWER(%s)
            """,
            (actual_symbol,),
        )

        compounds = add_compound_evidence_score(compounds)

    return {
        "gene_symbol": actual_symbol,
        "gene_source": "genes" if gene else "gene_candidates",
        "total_compounds": len(compounds),
        "ranking_method": (
            "Evidence metadata completeness. "
            "Source = 15, notes = 15, relationship = 10, "
            "evidence type = 20. Maximum = 60."
        ),
        "compounds": compounds,
        "comparison_note": (
            "Multiple compounds can be compared when multiple "
            "verified gene-compound links are available."
            if len(compounds) > 1
            else
            "Only one linked compound is available for this gene. "
            "A multi-compound comparison requires additional "
            "verified compound relationships."
            if len(compounds) == 1
            else
            "No compound relationships are registered for this gene."
        ),
        "important_note": (
            "This ranking measures evidence metadata completeness, "
            "not research quality, direct molecular binding, "
            "clinical effectiveness, or drug efficacy."
        ),
    }


# --------------------------------------------------
# RESEARCH REPORT
# --------------------------------------------------

@app.get("/genes/{gene_symbol}/research-report")
def get_gene_research_report(gene_symbol: str):
    gene, candidate = find_gene(gene_symbol)

    if not gene and not candidate:
        raise HTTPException(
            status_code=404,
            detail="Gene not found",
        )

    actual_symbol = get_actual_symbol(
        gene,
        candidate,
        gene_symbol,
    )

    proteins = []

    if gene:
        proteins = fetch_all(
            """
            SELECT p.*
            FROM proteins p
            JOIN gene_proteins gp
                ON p.protein_id = gp.protein_id
            WHERE gp.gene_id = %s
            """,
            (gene["gene_id"],),
        )

    evidence = fetch_all(
        """
        SELECT *
        FROM research_evidence
        WHERE LOWER(gene_symbol) = LOWER(%s)
        ORDER BY publication_year DESC
        """,
        (actual_symbol,),
    )

    compounds = []

    if gene:
        compounds = fetch_all(
            """
            SELECT
                c.compound_name,
                l.relationship_type,
                l.evidence_source,
                l.evidence_notes,
                l.evidence_type,
                l.pubmed_id,
                l.doi
            FROM gene_compound_links l
            JOIN genes g ON l.gene_id = g.gene_id
            JOIN compounds c ON l.compound_id = c.compound_id
            WHERE LOWER(g.gene_symbol) = LOWER(%s)
            """,
            (actual_symbol,),
        )

    return {
        "gene": gene if gene else candidate,
        "gene_source": "genes" if gene else "gene_candidates",
        "research_record_count": len(evidence),
        "research_evidence": evidence,
        "linked_compounds": compounds,
        "proteins": proteins,
        "important_note": (
            "Research associations do not automatically establish "
            "direct binding, causation, or human clinical effectiveness."
        ),
    }


# --------------------------------------------------
# COMPOUND PRIORITIZATION
# --------------------------------------------------

@app.get("/genes/{gene_symbol}/prioritization")
def prioritize_gene_compounds(gene_symbol: str):
    gene, candidate = find_gene(gene_symbol)

    if not gene and not candidate:
        raise HTTPException(
            status_code=404,
            detail="Gene not found",
        )

    actual_symbol = get_actual_symbol(
        gene,
        candidate,
        gene_symbol,
    )

    if gene:
        result = prioritize_compounds(actual_symbol)

        if result.get("message") == "Gene not found":
            raise HTTPException(
                status_code=404,
                detail="Gene not found",
            )

        return result

    evidence = fetch_all(
        """
        SELECT *
        FROM research_evidence
        WHERE LOWER(gene_symbol) = LOWER(%s)
        ORDER BY publication_year DESC
        """,
        (actual_symbol,),
    )

    return {
        "gene_symbol": actual_symbol,
        "gene_source": "gene_candidates",
        "total_gene_research_papers": len(evidence),
        "research_evidence": evidence,
        "total_compounds": 0,
        "compounds": [],
        "message": (
            "This candidate has no master gene record or registered "
            "compound links yet. Research evidence is shown separately."
        ),
        "important_note": (
            "Research evidence does not prove compound efficacy "
            "or direct molecular binding."
        ),
    }


# --------------------------------------------------
# GENE CANDIDATES
# --------------------------------------------------

@app.get("/gene-candidates")
def get_gene_candidates():
    return fetch_all(
        """
        SELECT *
        FROM gene_candidates
        ORDER BY
            CASE
                WHEN adjusted_p_value IS NULL THEN 1
                ELSE 0
            END,
            adjusted_p_value ASC
        """
    )


@app.get("/gene-candidates/search/{symbol}")
def search_gene_candidate(symbol: str):
    gene = fetch_one(
        """
        SELECT *
        FROM gene_candidates
        WHERE LOWER(symbol) = LOWER(%s)
        """,
        (symbol,),
    )

    if not gene:
        raise HTTPException(
            status_code=404,
            detail="Gene candidate not found",
        )

    return gene


@app.get("/gene-candidates/significant")
def get_significant_candidates():
    return fetch_all(
        """
        SELECT *
        FROM gene_candidates
        WHERE adjusted_p_value < 0.05
        ORDER BY adjusted_p_value ASC
        """
    )


@app.get("/gene-candidates/statistics")
def get_gene_candidate_statistics():
    result = fetch_one(
        """
        SELECT
            COUNT(*) AS total_genes,
            SUM(
                CASE
                    WHEN adjusted_p_value < 0.05
                    THEN 1 ELSE 0
                END
            ) AS significant_genes,
            SUM(
                CASE
                    WHEN adjusted_p_value >= 0.05
                         OR adjusted_p_value IS NULL
                    THEN 1 ELSE 0
                END
            ) AS exploratory_genes,
            SUM(
                CASE
                    WHEN age_association = 'Increases with age'
                    THEN 1 ELSE 0
                END
            ) AS increasing_with_age,
            SUM(
                CASE
                    WHEN age_association = 'Decreases with age'
                    THEN 1 ELSE 0
                END
            ) AS decreasing_with_age
        FROM gene_candidates
        """
    )

    return result

@app.get("/gene-candidates/{symbol}/details")
def get_gene_candidate_details(symbol: str):
    result = fetch_one(
        """
        SELECT *
        FROM gene_candidates
        WHERE LOWER(symbol) = LOWER(%s)
        """,
        (symbol,),
    )

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Gene candidate not found",
        )

    result["original_refseq_accession"] = result.get("protein_accession")
    result["mapped_proteins"] = get_proteins_for_gene(symbol)

    return result

@app.get("/gene-candidates/compare")
def compare_gene_candidates(gene1: str, gene2: str):
    results = fetch_all(
        """
        SELECT *
        FROM gene_candidates
        WHERE LOWER(symbol) = LOWER(%s)
           OR LOWER(symbol) = LOWER(%s)
        """,
        (gene1, gene2),
    )

    if len(results) != 2:
        raise HTTPException(
            status_code=404,
            detail="One or both gene candidates not found",
        )

    return {
        "gene_1": results[0],
        "gene_2": results[1],
    }


# --------------------------------------------------
# STATISTICAL GENE RANKING
# --------------------------------------------------

@app.get("/gene-candidates/ranking")
def rank_gene_candidates():
    results = fetch_all(
        """
        SELECT
            symbol,
            probe_id,
            spearman_correlation,
            p_value,
            adjusted_p_value,
            significance,
            age_association,
            evidence_status,
            protein_accession,
            protein_product
        FROM gene_candidates
        ORDER BY
            CASE
                WHEN adjusted_p_value < 0.05 THEN 0
                ELSE 1
            END,
            CASE
                WHEN adjusted_p_value IS NULL THEN 1
                ELSE 0
            END,
            adjusted_p_value ASC
        """
    )

    for rank, gene in enumerate(results, start=1):
        gene["rank"] = rank

    significant = sum(
        1 for gene in results
        if gene["adjusted_p_value"] is not None
        and gene["adjusted_p_value"] < 0.05
    )

    return {
        "total_ranked_genes": len(results),
        "significant_genes": significant,
        "other_genes": len(results) - significant,
        "ranking_method": (
            "Adjusted p-value; statistically significant genes "
            "first, lowest adjusted p-value first"
        ),
        "ranked_genes": results,
    }


@app.get("/gene-candidates/top-10")
def get_top_10_genes():
    results = fetch_all(
        """
        SELECT
            symbol,
            spearman_correlation,
            adjusted_p_value,
            age_association,
            evidence_status,
            protein_accession,
            protein_product
        FROM gene_candidates
        ORDER BY
            CASE
                WHEN adjusted_p_value IS NULL THEN 1
                ELSE 0
            END,
            adjusted_p_value ASC
        LIMIT 10
        """
    )

    return {
        "total_top_genes": len(results),
        "ranking_method": "Adjusted p-value (lowest first)",
        "top_10_genes": results,
    }


# --------------------------------------------------
# GENE AGING ANALYSIS
# --------------------------------------------------

@app.get("/genes/{gene_symbol}/aging-analysis")
def get_gene_aging_analysis(gene_symbol: str):
    result = fetch_one(
        """
        SELECT
            g.gene_id,
            c.symbol AS gene_symbol,
            g.gene_name,
            COALESCE(g.organism, 'Homo sapiens') AS organism,
            g.aging_evidence,
            g.ensembl_id,
            c.probe_id,
            c.spearman_correlation,
            c.p_value,
            c.adjusted_p_value,
            c.age_association,
            c.evidence_status,
            c.significance,
            c.protein_accession,
            c.protein_product,
            c.annotation_type,
            c.accession_status,
            c.definition
        FROM gene_candidates c
        LEFT JOIN genes g
            ON LOWER(g.gene_symbol) = LOWER(c.symbol)
        WHERE LOWER(c.symbol) = LOWER(%s)
        """,
        (gene_symbol,),
    )

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Gene aging analysis not found",
        )

    return result


# --------------------------------------------------
# PUBMED IMPORT
# --------------------------------------------------

@app.post("/pubmed/import/{gene_symbol}", dependencies=[Depends(require_admin)])
def import_gene_research(
    gene_symbol: str,
    email: str,
    max_results: int = 10,
):
    if not 1 <= max_results <= 100:
        raise HTTPException(
            status_code=400,
            detail="max_results must be between 1 and 100",
        )

    if not email or "@" not in email:
        raise HTTPException(
            status_code=400,
            detail="Please provide a valid email address",
        )

    try:
        report = import_pubmed(
            gene_symbol=gene_symbol,
            email=email,
            max_results=max_results,
        )
        setup_history_table()

        save_import_history(
            gene_symbol,
            "success",
            report=report
        )

        return {
            "message": "PubMed import completed successfully",
            **report,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        )

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"PubMed import failed: {str(error)}",
        )


@app.post("/pubmed/bulk-import", dependencies=[Depends(require_admin)])
def bulk_import_gene_research(
    email: str,
    offset: int = 0,
    limit: int = 5,
    max_results_per_gene: int = 10,
):
    try:
        report = bulk_import_pubmed(
            email=email,
            offset=offset,
            limit=limit,
            max_results_per_gene=max_results_per_gene,
        )
        return report

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Bulk PubMed import failed: {str(error)}",
        )


# --------------------------------------------------
# PUBMED IMPORT HISTORY
# --------------------------------------------------

@app.get("/pubmed/import-history")
def get_pubmed_import_history(
    gene_symbol: Optional[str] = None,
    limit: int = 50,
):
    if not 1 <= limit <= 500:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 500.",
        )

    conn = get_connection()

    try:
        query = "SELECT * FROM import_history"
        params = []

        if gene_symbol:
            query += " WHERE gene_symbol = %s"
            params.append(gene_symbol.strip().upper())

        query += " ORDER BY history_id DESC LIMIT %s"
        params.append(limit)

        rows = conn.execute(query, params).fetchall()

        return {
            "total_records": len(rows),
            "import_history": [dict(row) for row in rows],
        }

    except psycopg.Error:
        return {
            "total_records": 0,
            "import_history": [],
            "message": "No import history available yet.",
        }

    finally:
        conn.close()


@app.get("/pubmed/import-history/summary")
def get_import_history_summary():
    conn = get_connection()

    try:
        row = conn.execute(
            """
            SELECT
                COUNT(*) AS total_imports,
                SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END)
                    AS successful_imports,
                SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END)
                    AS failed_imports,
                SUM(new_records_inserted)
                    AS total_new_records,
                SUM(duplicate_records_skipped)
                    AS total_duplicates
            FROM import_history
            """
        ).fetchone()

        return {
            "total_imports": row["total_imports"] or 0,
            "successful_imports": row["successful_imports"] or 0,
            "failed_imports": row["failed_imports"] or 0,
            "total_new_records": row["total_new_records"] or 0,
            "total_duplicates": row["total_duplicates"] or 0,
        }

    except psycopg.Error:
        return {
            "message": "Import history is not available yet.",
            "total_imports": 0,
            "successful_imports": 0,
            "failed_imports": 0,
            "total_new_records": 0,
            "total_duplicates": 0,
        }

    finally:
        conn.close()


# --------------------------------------------------
# RESEARCH EVIDENCE REVIEW
# --------------------------------------------------

@app.get("/research-evidence/review")
def list_research_evidence(
    status: str = "pending",
    limit: int = 50,
):
    try:
        setup_review_system()

        records = get_review_records(
            status=status,
            limit=limit,
        )

        return {
            "total_records": len(records),
            "records": records,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


@app.post("/research-evidence/{evidence_id}/review", dependencies=[Depends(require_reviewer)])
def update_research_evidence_review(
    evidence_id: int,
    status: str,
):
    try:
        setup_review_system()

        return review_evidence(
            evidence_id=evidence_id,
            status=status,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


@app.get("/research-evidence/review/summary")
def research_evidence_review_summary():
    setup_review_system()

    conn = get_connection()

    try:
        rows = conn.execute(
            """
            SELECT
                review_status,
                COUNT(*)
            FROM research_evidence
            GROUP BY review_status
            """
        ).fetchall()

        summary = {
            "pending": 0,
            "approved": 0,
            "rejected": 0,
        }

        for status, count in rows:
            if status in summary:
                summary[status] = count

        return {
            "total_records": sum(summary.values()),
            "pending": summary["pending"],
            "approved": summary["approved"],
            "rejected": summary["rejected"],
        }

    finally:
        conn.close()




# --------------------------------------------------
# PROTEIN DATABASE AND IMPORT
# --------------------------------------------------

@app.post("/proteins/setup", dependencies=[Depends(require_admin)])
def setup_protein_database_api():
    try:
        return setup_protein_database()
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


@app.post("/proteins/import/{gene_symbol}", dependencies=[Depends(require_admin)])
def import_proteins_api(gene_symbol: str):
    try:
        return import_proteins_for_gene(gene_symbol)
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


@app.post("/proteins/bulk-import", dependencies=[Depends(require_admin)])
def bulk_import_proteins_api(limit: int = 20):
    if limit < 1 or limit > 307:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 307.",
        )

    try:
        return bulk_import_proteins(limit)
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


@app.get("/proteins")
def get_proteins_api(limit: int = 100):
    if limit < 1 or limit > 1000:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 1000.",
        )

    try:
        return get_all_proteins(limit)
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


@app.get("/genes/{gene_symbol}/proteins")
def get_gene_proteins_api(gene_symbol: str):
    try:
        return get_proteins_for_gene(gene_symbol)
    except ValueError as error:
        # get_proteins_for_gene raises ValueError when the gene is not in the
        # database. That means the caller asked for something that does not
        # exist, which is a 404; a 500 would wrongly claim the server broke.
        raise HTTPException(
            status_code=404,
            detail=str(error),
        )
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )