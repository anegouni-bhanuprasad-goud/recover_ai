import logging
import shutil
from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_role
from app.models.employee import Employee, UserRole
from app.models.loan import Loan
from app.schemas.rag import (
    PolicyIngestAllResponse,
    PolicyIngestResponse,
    RecommendationResponse,
    StoreInfoResponse,
)
from app.services.rag_service import get_loan_recommendation

from app.rag import (
    get_store_info,
    ingest_all_policies,
    ingest_policy,
    replace_policy,
)
from app.rag import config as rag_config

logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/rag",
    tags=["RAG - Recommendations & Policies"],
)

admin_required = require_role(UserRole.ADMIN)
manager_or_agent = require_role(UserRole.MANAGER, UserRole.RECOVERY_AGENT)
manager_required = require_role(UserRole.MANAGER)


# ---------------------------------------------------------------
# Recommendations
# ---------------------------------------------------------------

@router.post(
    "/recommend/{loan_id}",
    response_model=RecommendationResponse,
)
async def recommend(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(manager_or_agent),
):
    """
    Get a RAG-based recovery recommendation for a loan.

    Reads the loan from the DB, maps its fields to Lending Club format,
    retrieves relevant policy documents, and generates a recommendation
    via the configured LLM.
    """
    loan = (
        db.query(Loan)
        .filter(Loan.id == loan_id)
        .first()
    )

    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan not found",
        )

    # If current user is a manager, verify loan belongs to them
    if (
        current_user.role == UserRole.MANAGER
        and loan.manager_id != current_user.id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Loan does not belong to you",
        )

    try:
        result = await get_loan_recommendation(loan)
        return result
    except Exception as e:
        logger.exception(f"RAG recommendation failed for loan {loan_id}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Recommendation failed: {str(e)}",
        )


# ---------------------------------------------------------------
# Policy Management — Admin only
# ---------------------------------------------------------------

@router.post(
    "/policies/ingest",
    response_model=PolicyIngestResponse,
)
async def upload_and_ingest_policy(
    file: UploadFile = File(...),
    current_user: Employee = Depends(admin_required),
):
    """
    Upload a policy PDF and ingest it into the vector store.
    """
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are supported",
        )

    # Save to policies directory
    policies_dir = Path(rag_config.POLICIES_DIR)
    policies_dir.mkdir(parents=True, exist_ok=True)

    file_path = policies_dir / file.filename

    try:
        content = await file.read()
        file_path.write_bytes(content)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}",
        )

    # Ingest into vector store
    result = ingest_policy(file_path)

    return PolicyIngestResponse(**result)


@router.post(
    "/policies/ingest-all",
    response_model=PolicyIngestAllResponse,
)
def ingest_all(
    current_user: Employee = Depends(admin_required),
):
    """
    Ingest all PDF files from the policies directory.
    """
    try:
        results = ingest_all_policies()
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )

    succeeded = [r for r in results if r["success"]]
    failed = [r for r in results if not r["success"]]

    return PolicyIngestAllResponse(
        results=[PolicyIngestResponse(**r) for r in results],
        total_ingested=len(succeeded),
        total_failed=len(failed),
    )


@router.post(
    "/policies/replace",
    response_model=PolicyIngestResponse,
)
async def replace_and_ingest_policy(
    file: UploadFile = File(...),
    current_user: Employee = Depends(admin_required),
):
    """
    Replace an existing policy: deletes old chunks and ingests new PDF.
    """
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are supported",
        )

    policies_dir = Path(rag_config.POLICIES_DIR)
    policies_dir.mkdir(parents=True, exist_ok=True)
    file_path = policies_dir / file.filename

    content = await file.read()
    file_path.write_bytes(content)

    result = replace_policy(file_path)

    return PolicyIngestResponse(
        success=result["success"],
        source=result["source"],
        pages=0,
        chunks_added=result.get("new_chunks_added", 0),
        error=result.get("error"),
    )


@router.get(
    "/policies",
    response_model=list[str],
)
def list_policies(
    current_user: Employee = Depends(manager_or_agent),
):
    """List all ingested policy documents."""
    info = get_store_info()
    return info["policies_loaded"]


@router.get(
    "/store-info",
    response_model=StoreInfoResponse,
)
def store_info(
    current_user: Employee = Depends(admin_required),
):
    """Get vector store status and statistics."""
    info = get_store_info()
    return StoreInfoResponse(
        total_chunks=info["total_chunks"],
        policies_loaded=info["policies_loaded"],
        persist_dir=str(info["persist_dir"]),
        embedding_model=info["embedding_model"],
        collection_name=info["collection_name"],
        cache=info.get("cache"),
    )
