from pathlib import Path
from typing import Optional, Literal

from fastapi import Depends, APIRouter, HTTPException, Query
from backend.auth import require_admin, require_reviewer
from fastapi.responses import FileResponse
from pydantic import BaseModel

from backend.evidence_review import (
    setup_review_system,
    review_evidence,
    get_review_records,
    review_gene_compound_link,
    get_gene_compound_review_records,
    get_review_history,
)

from backend.review_analytics import get_review_analytics

from backend.database_backup import (
    create_database_backup,
    list_database_backups,
    check_backup_integrity,
    BACKUP_DIR,
)

from backend.database_health import get_database_health


router = APIRouter(
    prefix="/evidence-review",
    tags=["Evidence Review"]
)


class ReviewInput(BaseModel):
    status: Literal["pending", "approved", "rejected"]


def _handle_value_error(error):
    raise HTTPException(
        status_code=400,
        detail=str(error)
    )


@router.get("/setup", dependencies=[Depends(require_admin)])
def setup_reviews():
    try:
        return setup_review_system()
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not initialize the review system."
        )


@router.get("/research")
def research_reviews(
    status: str = "pending",
    limit: int = Query(default=50, ge=1, le=500)
):
    try:
        return get_review_records(status, limit)
    except ValueError as error:
        _handle_value_error(error)
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve research review records."
        )


@router.post("/research/{evidence_id}", dependencies=[Depends(require_reviewer)])
def update_research_review(
    evidence_id: int,
    data: ReviewInput
):
    if evidence_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid evidence ID."
        )

    try:
        return review_evidence(evidence_id, data.status)
    except ValueError as error:
        _handle_value_error(error)
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not update research evidence review."
        )


@router.get("/gene-compounds")
def gene_compound_reviews(
    status: str = "pending",
    limit: int = Query(default=50, ge=1, le=500)
):
    try:
        return get_gene_compound_review_records(status, limit)
    except ValueError as error:
        _handle_value_error(error)
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve gene-compound review records."
        )


@router.post("/gene-compounds/{link_id}", dependencies=[Depends(require_reviewer)])
def update_gene_compound_review(
    link_id: int,
    data: ReviewInput
):
    if link_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid relationship ID."
        )

    try:
        return review_gene_compound_link(link_id, data.status)
    except ValueError as error:
        _handle_value_error(error)
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not update gene-compound review."
        )


@router.get("/history")
def review_history(
    record_type: Optional[str] = None,
    record_id: Optional[int] = Query(default=None, ge=1),
    limit: int = Query(default=100, ge=1, le=500)
):
    try:
        return get_review_history(
            record_type,
            record_id,
            limit
        )
    except ValueError as error:
        _handle_value_error(error)
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve review history."
        )


@router.get("/analytics")
def review_analytics():
    try:
        return get_review_analytics()
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not generate review analytics."
        )


@router.post("/backup", dependencies=[Depends(require_admin)])
def create_backup():
    try:
        return create_database_backup()
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not create database backup."
        )


@router.get("/backups", dependencies=[Depends(require_admin)])
def get_backups():
    try:
        return list_database_backups()
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve database backups."
        )


@router.get("/backups/{file_name}/download", dependencies=[Depends(require_admin)])
def download_backup(file_name: str):
    try:
        if (
            not file_name
            or Path(file_name).name != file_name
            or "/" in file_name
            or "\\" in file_name
            or not file_name.startswith("aging_platform_backup_")
            or not file_name.endswith(".db")
        ):
            raise HTTPException(
                status_code=400,
                detail="Invalid backup filename."
            )

        backup_directory = BACKUP_DIR.resolve()
        original_path = BACKUP_DIR / file_name

        if original_path.is_symlink():
            raise HTTPException(
                status_code=400,
                detail="Symbolic links are not allowed."
            )

        backup_path = original_path.resolve()

        if backup_path.parent != backup_directory:
            raise HTTPException(
                status_code=400,
                detail="Invalid backup path."
            )

        if not backup_path.is_file():
            raise HTTPException(
                status_code=404,
                detail="Backup file not found."
            )

        return FileResponse(
            path=str(backup_path),
            filename=file_name,
            media_type="application/x-sqlite3"
        )

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not download the database backup."
        )


@router.get("/backups/{file_name}/integrity", dependencies=[Depends(require_admin)])
def verify_backup(file_name: str):
    try:
        return check_backup_integrity(file_name)
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not verify backup integrity."
        )


@router.get("/database-health")
def database_health():
    try:
        return get_database_health()
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve database health."
        )