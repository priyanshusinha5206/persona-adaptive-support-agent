"""
Pydantic data models for request/response schemas.
"""
from typing import Literal
from pydantic import BaseModel, Field


# ─── Input ───────────────────────────────────────────────────────────────────

class QueryIn(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=2000,
        description="The customer's support message",
        examples=["I'm getting 429 error in API"],
    )


# ─── Internal / Agent Models ─────────────────────────────────────────────────

PersonaLabel = Literal["technical_expert", "frustrated_user", "business_executive"]

HallucinationRisk = Literal["Low", "Medium", "High"]


class CritiqueResult(BaseModel):
    semantic_alignment: int = Field(ge=1, le=10, description="How well the reply uses KB content (1–10)")
    tone_correctness: int = Field(ge=1, le=10, description="How well tone matches the detected persona (1–10)")
    helpfulness: int = Field(ge=1, le=10, description="How actionable and clear the reply is (1–10)")
    hallucination_risk: HallucinationRisk = Field(description="Risk of reply containing unverified information")
    suggestions: str | None = Field(default=None, description="Suggestions if any score < threshold")


class EscalationPayload(BaseModel):
    detected_persona: PersonaLabel
    customer_message: str
    kb_used: str = Field(description="First 500 chars of the KB context used")
    reason: str


# ─── Response Schemas ─────────────────────────────────────────────────────────

class SupportResponse(BaseModel):
    status: Literal["resolved"] = "resolved"
    persona: PersonaLabel
    reply: str
    critique: CritiqueResult


class EscalatedResponse(BaseModel):
    status: Literal["escalated"] = "escalated"
    handoff: EscalationPayload
    message_to_customer: str


class HealthResponse(BaseModel):
    status: str
    mock_mode: bool
    model: str
