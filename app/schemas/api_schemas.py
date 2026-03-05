from pydantic import BaseModel, Field
from typing import List, Optional


class HealthResponse(BaseModel):
    status: str
    version: str
    service: str


class IngestRequest(BaseModel):
    docs_dir: Optional[str] = None


class IngestResponse(BaseModel):
    ingested: int
    message: str


class PredictRequest(BaseModel):
    customer_id: int


class Evidence(BaseModel):
    source: str
    doc_link: str
    quote: str
    doc_id: str


class PredictResponse(BaseModel):
    customer_id: int
    churn_score: float = Field(..., ge=0.0, le=1.0)
    risk_level: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    factors: List[str]
    warnings: List[str]
    evidence: List[Evidence]


class ChatRequest(BaseModel):
    user_id: str
    message: str


class ChatResponse(BaseModel):
    answer: str
    rationale: str
    evidence: List[Evidence]
    actions_taken: List[str]
    confidence: float = Field(..., ge=0.0, le=1.0)
    warnings: List[str]
