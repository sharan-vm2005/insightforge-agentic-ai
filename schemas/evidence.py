from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field


class Evidence(BaseModel):
    evidence_id: str = Field(default_factory=lambda: str(uuid4()))
    task_id: str
    title: str
    url: str
    content: str
    relevance_score: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0
    )
    retrieved_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class Claim(BaseModel):
    claim_id: str = Field(
        default_factory=lambda: str(uuid4())
    )
    statement: str
    evidence_ids: list[str] = Field(
        default_factory=list
    )


class VerifiedClaim(BaseModel):
    claim_id: str
    statement: str
    status: Literal[
        "supported",
        "unsupported",
        "contradicted",
        "uncertain"
    ]
    evidence_ids: list[str] = Field(
        default_factory=list
    )
    explanation: str


class FactCheckResult(BaseModel):
    verified_claims: list[VerifiedClaim] = Field(
        default_factory=list
    )
    requires_revision: bool = False
    revision_queries: list[str] = Field(
        default_factory=list
    )