from pydantic import BaseModel, Field

from schemas.evidence import Claim


class MarketAnalysis(BaseModel):
    market_overview: str
    competitors: list[str] = Field(default_factory=list)
    trends: list[str] = Field(default_factory=list)
    opportunities: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    claims: list[Claim] = Field(default_factory=list)


class DataAnalysis(BaseModel):
    rows: int = 0
    columns: int = 0
    column_names: list[str] = Field(default_factory=list)
    summary: str = ""
    metrics: dict = Field(default_factory=dict)
    insights: list[str] = Field(default_factory=list)


class Citation(BaseModel):
    evidence_id: str
    title: str
    url: str


class FinalReport(BaseModel):
    title: str
    executive_summary: str
    market_overview: str
    competitor_analysis: str
    data_analysis: str = ""
    opportunities: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    citations: list[Citation] = Field(default_factory=list)
