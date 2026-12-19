from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    query: str = Field(min_length=10, max_length=5000)
    csv_data: str | None = None


class ResearchTask(BaseModel):
    task_id: str = Field(default_factory=lambda: str(uuid4()))
    title: str
    description: str
    search_query: str
    priority: Literal["low", "medium", "high"] = "medium"


class ResearchPlan(BaseModel):
    objective: str
    tasks: list[ResearchTask] = Field(min_length=1,max_length=10)
    requires_data_analysis: bool = False