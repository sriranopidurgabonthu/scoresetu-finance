"""Pydantic schemas for ScoreSetu API."""

from __future__ import annotations

from typing import Any, Literal, Optional
from pydantic import BaseModel, Field

LangCode = Literal["en", "hi", "te"]


class FeatureVector(BaseModel):
    income_regularity_cv: float = Field(..., ge=0.0)
    avg_income_gap_days: float = Field(..., ge=0.0)
    avg_monthly_balance: float
    min_monthly_balance: float
    low_balance_days: int = Field(..., ge=0)
    bill_timeliness_ratio: float = Field(..., ge=0.0, le=1.0)
    expense_to_income_ratio: float = Field(..., ge=0.0)
    savings_rate: float = Field(..., ge=-1.0, le=1.0)
    weekly_cashflow_volatility: float = Field(..., ge=0.0)
    txn_diversity_score: float = Field(..., ge=0.0, le=1.0)
    counterparty_stability: float = Field(..., ge=0.0, le=1.0)
    months_of_data: float = Field(..., ge=0.0)
    txn_count: int = Field(..., ge=0)


class FactorContribution(BaseModel):
    feature: str
    label: str
    value: float
    points: int
    explanation: str


class RoadmapAction(BaseModel):
    action_id: str
    title: str
    description: str
    estimated_gain: int
    horizon: str


class LenderSummary(BaseModel):
    recommended_limit_inr: int
    recommended_tenure_months: int
    confidence: Literal["Low", "Medium", "High"]
    decision_framing: str
    risk_flags: list[str]
    adverse_action_notice: Optional[str] = None


class ScoreRequest(BaseModel):
    persona_id: Optional[str] = None
    user_ref: Optional[str] = None
    features: Optional[FeatureVector] = None
    consent_granted: bool = False
    lang: LangCode = "en"


class ScoreResponse(BaseModel):
    user_ref: str
    score: int = Field(..., ge=300, le=900)
    base_score: int
    risk_band: Literal["Low", "Medium", "High"]
    confidence: Literal["Low", "Medium", "High"]
    confidence_reason: str
    features: FeatureVector
    top_positive: list[FactorContribution]
    top_negative: list[FactorContribution]
    all_factors: list[FactorContribution]
    roadmap: list[RoadmapAction]
    lender_summary: LenderSummary
    model_version: str
    audit_id: Optional[int] = None


class SimulateRequest(BaseModel):
    base_features: FeatureVector
    overrides: dict[str, float] = Field(default_factory=dict)
    lang: LangCode = "en"


class SimulateResponse(BaseModel):
    base_score: int
    simulated_score: int
    delta: int
    risk_band: Literal["Low", "Medium", "High"]
    top_positive: list[FactorContribution]
    top_negative: list[FactorContribution]


class PersonaSummary(BaseModel):
    id: str
    name: str
    persona_type: str
    masked_account: str
    occupation: str
    region: str
    summary: str


class TransactionPreview(BaseModel):
    date: str
    amount: float
    direction: str
    category: str
    counterparty_type: str
    running_balance: float
    due_date: Optional[str] = None


class PersonaDetail(BaseModel):
    profile: PersonaSummary
    features: FeatureVector
    transactions_preview: list[TransactionPreview]


class UploadResponse(BaseModel):
    user_ref: str
    txn_count: int
    months_of_data: float
    features: FeatureVector
    warnings: list[str]


class AuditLogItem(BaseModel):
    id: int
    timestamp: str
    user_ref: str
    source_type: str
    model_version: str
    score: int
    risk_band: str
    confidence: str
    top_factors: list[dict[str, Any]]
