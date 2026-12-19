from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict
)


class HealthResponse(BaseModel):
    status: str
    application: str
    environment: str
    execution_mode: str
    llm_provider: str
    database: str


class ReportSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    query: str
    title: str
    status: str
    execution_mode: str
    execution_time: float
    evidence_count: int
    revision_count: int
    support_rate: float
    created_at: datetime


class ReportResponse(ReportSummary):
    report_data: dict
    fact_check_data: dict
    citation_labels: dict
    data_analysis: dict
    agent_logs: list[str]
    errors: list[str]


class DeleteResponse(BaseModel):
    message: str
    report_id: str