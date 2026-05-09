from typing import List, Optional

from pydantic import BaseModel, Field


class TextAskRequest(BaseModel):
    message: str


class VerificationInput(BaseModel):
    url: Optional[str] = None
    claim_text: Optional[str] = None
    listing_text: Optional[str] = None
    area: Optional[str] = None
    bhk: Optional[int] = None
    rent: Optional[int] = None


class EvidenceItem(BaseModel):
    source_type: str
    url: str
    title: str
    snippet: str
    extracted_claims: List[str] = Field(default_factory=list)
    timestamp: str


class ClaimAssessment(BaseModel):
    claim: str
    verdict: str
    confidence: float
    rationale: str
    evidence_urls: List[str] = Field(default_factory=list)


class VerificationResult(BaseModel):
    verdict: str
    confidence: float
    findings: List[ClaimAssessment] = Field(default_factory=list)
    contradictions: List[str] = Field(default_factory=list)
    sources: List[EvidenceItem] = Field(default_factory=list)
    trace: List[str] = Field(default_factory=list)
    summary: str = ""
    response_mode: str = "verification_sync"


class VerificationRequest(BaseModel):
    mode: str = "sync"
    target_type: str
    input: VerificationInput
    max_sources: int = 5
    include_trace: bool = True


class VerificationJob(BaseModel):
    job_id: str
    status: str
    progress: float
    request: VerificationRequest
    result: Optional[VerificationResult] = None
    error: Optional[str] = None


class VerificationJobCreated(BaseModel):
    job_id: str
    status: str


class SourceItem(BaseModel):
    title: str
    url: str
    snippet: str


class RentRadarResponse(BaseModel):
    query: str
    transcript: Optional[str] = None
    intent: str
    area: Optional[str] = None
    bhk: Optional[int] = None
    rent: Optional[int] = None
    truth_score: int
    risk_level: str
    fair_rent_range: str
    pricing_analysis: str
    area_insights: str
    scam_signals: List[str]
    questions_to_ask: List[str]
    negotiation_script: str
    text_response: str
    sources: List[SourceItem] = Field(default_factory=list)
    llm_used: bool = False
    response_mode: str = "deterministic_fallback"
    audio_url: Optional[str] = None


class HealthResponse(BaseModel):
    status: str
    service: str


class SeedResponse(BaseModel):
    status: str
    rentals_indexed: int
    areas_indexed: int
    data_source: str
