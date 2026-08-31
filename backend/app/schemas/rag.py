from pydantic import BaseModel


class PolicySource(BaseModel):
    source: str
    page: int
    relevance_score: float
    excerpt: str


class RecommendationLabels(BaseModel):
    risk: str | None = None
    bucket: str | None = None


class RecommendationSections(BaseModel):
    summary: str | None = None
    dpd_bucket: str | None = None
    risk_level: str | None = None
    strategy: str | None = None
    channels: str | None = None
    escalation: str | None = None
    settlement: str | None = None
    reasoning: str | None = None
    regulatory: str | None = None


class RecommendationMetadata(BaseModel):
    cached: bool = False
    pii_removed: list[str] = []


class RecommendationResponse(BaseModel):
    sections: RecommendationSections
    labels: RecommendationLabels
    full_recommendation: str | None = None
    sources: list[PolicySource] = []
    metadata: RecommendationMetadata


class PolicyIngestResponse(BaseModel):
    success: bool
    source: str
    pages: int = 0
    chunks_added: int = 0
    error: str | None = None


class PolicyIngestAllResponse(BaseModel):
    results: list[PolicyIngestResponse]
    total_ingested: int
    total_failed: int


class StoreInfoResponse(BaseModel):
    total_chunks: int
    policies_loaded: list[str]
    persist_dir: str
    embedding_model: str
    collection_name: str
    cache: dict | None = None
