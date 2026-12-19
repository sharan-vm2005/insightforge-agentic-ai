import operator

from typing import Annotated, TypedDict

from schemas.research import (
    ResearchPlan,
    ResearchTask
)

from schemas.evidence import (
    Evidence,
    FactCheckResult
)

from schemas.report import (
    MarketAnalysis,
    DataAnalysis,
    FinalReport
)


class ResearchState(TypedDict, total=False):

    # User input
    query: str
    csv_data: str | None

    # Research planning
    research_plan: ResearchPlan

    # Research tasks for the current round
    active_tasks: list[ResearchTask]

    # Accumulated research evidence
    evidence: Annotated[list[Evidence],operator.add]

    # Deduplicated evidence
    merged_evidence: list[Evidence]

    # Analysis
    market_analysis: MarketAnalysis
    data_analysis: DataAnalysis

    # Verification
    fact_check_result: FactCheckResult

    # Revision management
    revision_count: int
    revision_queries: list[str]

    # Final output
    final_report: FinalReport
    citation_labels: dict[str, str]

    # Execution tracking
    agent_logs: Annotated[list[str],operator.add]

    errors: Annotated[list[str],operator.add]


class ResearchWorkerState(TypedDict):
    task: ResearchTask