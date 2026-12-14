from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field


class ExtractedDocumentData(BaseModel):
    document_type: str = Field(description="Category such as invoice, receipt, contract, report, or other")
    vendor_or_issuer: Optional[str] = Field(default=None, description="Issuing organization or entity")
    document_date: Optional[str] = Field(default=None, description="Date on document in YYYY-MM-DD if found")
    total_amount: Optional[float] = Field(default=None, description="Primary monetary total if present")
    currency: Optional[str] = Field(default=None, description="Currency code like INR, USD, EUR")
    line_item_count: int = Field(default=0, ge=0, description="Number of line items or key sections")
    summary: str = Field(description="Concise 1-2 sentence summary of the document")


class AnomalyResult(BaseModel):
    is_anomaly: bool
    anomaly_score: float
    risk_level: Literal["low", "medium", "high"]
    reason: str


class DocumentAnalysisResponse(BaseModel):
    id: int
    filename: str
    content_type: Optional[str]
    size_bytes: int
    extracted: ExtractedDocumentData
    anomaly: AnomalyResult
    created_at: datetime
