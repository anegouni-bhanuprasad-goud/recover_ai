"""RAG configuration. Paths live under helper_files so the API can ingest policies on startup."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

HELPER_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = Path(__file__).resolve().parents[4]

POLICIES_DIR = HELPER_DIR / "policies"
SOURCE_POLICIES_DIR = PROJECT_ROOT / "Recover_ai-main-rag-code" / "policies"
CHROMA_PERSIST_DIR = HELPER_DIR / "chroma_db"

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "google")
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-2.0-flash")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.2"))

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))
TOP_K = int(os.getenv("TOP_K", "5"))

CHROMA_COLLECTION_NAME = os.getenv("CHROMA_COLLECTION_NAME", "bank_policies")

CACHE_ENABLED = os.getenv("CACHE_ENABLED", "true").lower() == "true"
CACHE_MAX_SIZE = int(os.getenv("CACHE_MAX_SIZE", "100"))
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "3600"))

MAX_PDF_SIZE_MB = int(os.getenv("MAX_PDF_SIZE_MB", "50"))
