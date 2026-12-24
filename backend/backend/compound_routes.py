from fastapi import Depends, APIRouter, HTTPException, Query
from backend.auth import require_admin, require_reviewer
from pydantic import BaseModel, Field
from typing import Optional, List

from backend.compound_importer import import_compound
from backend.bulk_compound_importer import bulk_import_compounds

from backend.gene_compound_manager import (
    add_gene_compound_relationship,
    get_gene_compound_relationships,
    get_compound_gene_relationships
)


router = APIRouter(
    prefix="/compounds",
    tags=["Compounds"]
)


class CompoundRequest(BaseModel):
    compound_name: str = Field(..., min_length=1, max_length=200)
    compound_type: Optional[str] = None
    description: Optional[str] = None
    expected_cid: str = Field(..., min_length=1)


class BulkCompoundRequest(BaseModel):
    compound_names: Optional[List[str]] = None


class GeneCompoundRequest(BaseModel):
    gene_symbol: str = Field(..., min_length=1, max_length=100)
    compound_name: str = Field(..., min_length=1, max_length=200)
    relationship_type: str = Field(..., min_length=1)
    evidence_source: str = Field(..., min_length=1)
    evidence_type: Optional[str] = None
    evidence_notes: Optional[str] = None
    pubmed_id: Optional[str] = None
    doi: Optional[str] = None


# -----------------------------------------
# Import Single Compound
# -----------------------------------------

@router.post("/import", dependencies=[Depends(require_admin)])
def import_single_compound(request: CompoundRequest):
    try:
        compound_name = request.compound_name.strip()

        if not compound_name:
            raise HTTPException(
                status_code=400,
                detail="Compound name cannot be empty."
            )

        return import_compound(
    compound_name=compound_name,
    compound_type=request.compound_type,
    description=request.description,
    expected_cid=request.expected_cid
)
    except HTTPException:
        raise

    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail=(
                "An internal error occurred while "
                "importing the compound."
            )
        )


# -----------------------------------------
# Bulk Import Compounds
# -----------------------------------------

@router.post("/bulk-import", dependencies=[Depends(require_admin)])
def import_multiple_compounds(request: BulkCompoundRequest):
    try:
        return bulk_import_compounds(
            compound_names=request.compound_names
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail=(
                "An internal error occurred during "
                "bulk compound import."
            )
        )


# -----------------------------------------
# Link Compound With Gene
# -----------------------------------------


@router.post("/link-gene", dependencies=[Depends(require_reviewer)])
def link_compound_to_gene(request: GeneCompoundRequest):
    try:
        result = add_gene_compound_relationship(
            gene_symbol=request.gene_symbol,
            compound_name=request.compound_name,
            relationship_type=request.relationship_type,
            evidence_source=request.evidence_source,
            evidence_type=request.evidence_type,
            evidence_notes=request.evidence_notes,
            pubmed_id=request.pubmed_id,
            doi=request.doi,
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
            detail="An internal error occurred while linking the gene and compound.",
        )

# -----------------------------------------
# Get Compounds Linked With a Gene
# -----------------------------------------

@router.get("/gene/{gene_symbol}")
def get_gene_compounds(
    gene_symbol: str,
    review_status: Optional[str] = Query(
        default=None,
        description="Filter by pending, approved or rejected"
    )
):
    try:
        return get_gene_compound_relationships(
            gene_symbol=gene_symbol,
            review_status=review_status
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail=(
                "An internal error occurred while "
                "retrieving gene-compound relationships."
            )
        )


# -----------------------------------------
# Get Genes Linked With a Compound
# -----------------------------------------

@router.get("/{compound_name}/genes")
def get_compound_genes(
    compound_name: str,
    review_status: Optional[str] = Query(
        default=None,
        description="Filter by pending, approved or rejected"
    )
):
    try:
        return get_compound_gene_relationships(
            compound_name=compound_name,
            review_status=review_status
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail=(
                "An internal error occurred while "
                "retrieving compound-gene relationships."
            )
        )