from typing import Literal
from langgraph.types import Send
from config.settings import settings
from orchestration.state import ResearchState
from schemas.research import ResearchTask


def prepare_initial_research(
    state: ResearchState
) -> dict:

    return {
        "active_tasks": list(
            state["research_plan"].tasks
        ),
        "agent_logs": [
            "Initial research tasks prepared"
        ]
    }


def dispatch_researchers(
    state: ResearchState
) -> list[Send] | str:

    tasks = state.get("active_tasks", [])
    if not tasks:
        return "merge_evidence"

    return [
        Send(
            "parallel_researcher",
            {"task": task}
        )
        for task in tasks
    ]


def route_data_analysis(
    state: ResearchState
) -> Literal["data_analyst", "fact_checker"]:

    plan = state["research_plan"]
    has_csv = bool(state.get("csv_data"))
    already_analyzed = (
        "data_analysis" in state
    )

    if (
        has_csv
        and plan.requires_data_analysis
        and not already_analyzed
    ):
        return "data_analyst"
    return "fact_checker"


def route_after_fact_check(
    state: ResearchState
) -> Literal["revision_planner", "report_writer"]:

    result = state["fact_check_result"]
    revision_count = state.get("revision_count",0)

    if (
        result.requires_revision
        and result.revision_queries
        and revision_count
        < settings.max_research_revisions
    ):
        return "revision_planner"

    return "report_writer"


def prepare_revision(
    state: ResearchState
) -> dict:

    revision_count = (
        state.get("revision_count", 0) + 1
    )

    queries = list(
        dict.fromkeys(
            query.strip()
            for query in state.get(
                "revision_queries",
                []
            )
            if query.strip()
        )
    )

    queries = queries[:settings.max_research_tasks]
    tasks = [
        ResearchTask(
            title=f"Revision research {index}",
            description=(
                "Investigate unresolved "
                "or uncertain claims"
            ),
            search_query=query,
            priority="high"
        )

        for index, query in enumerate(
            queries,
            start=1
        )
    ]

    return {
        "active_tasks": tasks,
        "revision_count": revision_count,
        "agent_logs": [
            f"Revision round {revision_count} started",
            f"Prepared {len(tasks)} revision tasks"
        ]
    }