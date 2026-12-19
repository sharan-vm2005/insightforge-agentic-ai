from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import (
    String,
    Text,
    Integer,
    Float,
    DateTime,
    JSON
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column
)

from backend.database.connection import Base


class ResearchReport(Base):
    __tablename__ = "research_reports"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )
    query: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
    title: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(30),
        default="completed"
    )
    execution_mode: Mapped[str] = mapped_column(
        String(30),
        default="local"
    )
    execution_time: Mapped[float] = mapped_column(
        Float,
        default=0.0
    )
    evidence_count: Mapped[int] = mapped_column(
        Integer,
        default=0
    )
    revision_count: Mapped[int] = mapped_column(
        Integer,
        default=0
    )
    support_rate: Mapped[float] = mapped_column(
        Float,
        default=0.0
    )
    report_data: Mapped[dict] = mapped_column(
        JSON,
        nullable=False
    )
    fact_check_data: Mapped[dict] = mapped_column(
        JSON,
        default=dict
    )
    citation_labels: Mapped[dict] = mapped_column(
        JSON,
        default=dict
    )
    data_analysis: Mapped[dict] = mapped_column(
        JSON,
        default=dict
    )
    agent_logs: Mapped[list] = mapped_column(
        JSON,
        default=list
    )
    errors: Mapped[list] = mapped_column(
        JSON,
        default=list
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )