from pydantic import BaseModel


class PredictionResponse(BaseModel):
    loan_id: int
    loan_code: str
    probability: float
    probability_percent: float
    predicted_class: int
    prediction: str  # "DEFAULT" or "NON-DEFAULT"
    threshold: float
    recommendation: str  # "AI agent" or "Human agent"


class PredictionBatchItem(BaseModel):
    loan_id: int
    loan_code: str
    probability: float
    prediction: str
    recommendation: str
    error: str | None = None


class PredictionBatchResponse(BaseModel):
    results: list[PredictionBatchItem]
    total_processed: int
    total_defaults: int
    total_non_defaults: int
