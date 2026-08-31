import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.models import Employee, LoginLog
from app.routers.auth import router as auth_router
from app.routers.test import router as test_router
from app.routers.admin import router as admin_router
from app.routers.manager import router as manager_router
from app.routers.loan import router as loan_router
from app.routers.rag import router as rag_router
from app.routers.ml import router as ml_router

logger = logging.getLogger(__name__)


app = FastAPI(
    title="BFSI Recovery Management Platform",
)

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "*"
]


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


Base.metadata.create_all(bind=engine)


app.include_router(auth_router)
app.include_router(test_router)
app.include_router(admin_router)
app.include_router(manager_router)
app.include_router(loan_router)
app.include_router(rag_router)
app.include_router(ml_router)


@app.on_event("startup")
def startup_auto_ingest_policies():
    """Auto-ingest policies on startup if the vector store is empty."""
    try:
        from app.rag import get_store_info, ingest_all_policies

        info = get_store_info()
        if info["total_chunks"] == 0:
            logger.info(
                "Vector store is empty — auto-ingesting policies..."
            )
            results = ingest_all_policies()
            succeeded = sum(1 for r in results if r["success"])
            failed = sum(1 for r in results if not r["success"])
            logger.info(
                f"Auto-ingest complete: {succeeded} succeeded, "
                f"{failed} failed"
            )
        else:
            logger.info(
                f"Vector store has {info['total_chunks']} chunks "
                f"from {len(info['policies_loaded'])} policies — "
                f"skipping auto-ingest"
            )
    except FileNotFoundError:
        logger.warning(
            "policies/ directory not found — skipping auto-ingest. "
            "Use the /api/rag/policies/ingest endpoint to add policies."
        )
    except Exception as e:
        logger.warning(
            f"Auto-ingest failed (non-fatal): {e}. "
            "The app will still start; ingest policies manually."
        )


@app.get("/")
def root():
    return {
        "message": "BFSI backend is running"
    }