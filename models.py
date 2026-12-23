from typing import Literal, Optional, TypedDict
from pydantic import BaseModel, Field

class Article(TypedDict):
    id: str
    title: Optional[str]
    url: str
    queries: list[str]
    published: Optional[str]
    source: Optional[str]
    content: str

class Entity(TypedDict):
    id: int
    name: str
    ticker: str
    exchange: str
    country: str
    cik: str

class Alias(TypedDict):
    entity_id: int
    alias: str

class Link(TypedDict):
    article_id: str
    entity_id: int
    role: str

class Mention(BaseModel):
    name: str
    role: Literal["primary_subject", "mentioned", "competitor"]
    evidence: str

class MentionOutput(BaseModel):
    mentions: list[Mention]

class Extraction(TypedDict):
    article_id: str
    status: Literal["COMPLETED", "FAILED", "REVIEW_REQUIRED"]
    result: dict
    model: str

class Assessment(BaseModel):
    impact: Literal["POSITIVE", "NEGATIVE", "NEUTRAL", "MIXED"]
    impact_magnitude: Literal["LOW", "MODERATE", "HIGH"]
    summary: str

class Prediction(BaseModel):
    direction: Literal["UP", "DOWN", "FLAT", "UNCLEAR"]
    time_horizon: Literal["SHORT_TERM", "MEDIUM_TERM", "LONG_TERM"]
    expected_impact: Literal["LOW", "MODERATE", "HIGH"]

class Signal(BaseModel):
    action: Literal["BUY", "SELL", "HOLD", "NO_TRADE"]
    confidence: float = Field(ge=0, le=1)

class Evidence(BaseModel):
    supporting_factors: list[str]
    contradicting_factors: list[str]

class Review(BaseModel):
    review_after_hours: int
    invalidation_conditions: list[str]

class AnalysisOutput(BaseModel):
    assessment: Assessment
    prediction: Prediction
    signal: Signal
    evidence: Evidence
    review: Review
