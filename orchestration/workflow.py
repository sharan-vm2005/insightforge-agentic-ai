import logging

from functools import lru_cache

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from config.settings import settings

from orchestration.state import ResearchState

from orchestration.routing import (
    prepare_initial_research,
    dispatch_researchers,
    route_data_analysis,
    route_after_fact_check,
    prepare_revision
)

from agents.supervisor import supervisor_agent

from agents.researcher import parallel_researcher

from agents.market_analyst import (
    market_analyst_agent
)

from agents.data_analyst import (
    data_analyst_agent
)

from agents.fact_checker import (
    fact_checker_agent
)

from agents.report_writer import (
    report_writer_agent
)

from tools.evidence_validator import (
    deduplicate_evidence
)

from schemas.research import ResearchRequest


logger = logging.getLogger(__name__)


def merge_evidence_node(
    state: ResearchState
) -> dict:

    evidence = state.get("evidence", [])

    merged = deduplicate_evidence(
        evidence
    )

    return {
        "merged_evidence": merged,
        "agent_logs": [
            f"Total evidence: {len(evidence)}",
            f"Unique evidence: {len(merged)}",
            f"Duplicates removed: "
            f"{len(evidence) - len(merged)}"
        ]
    }


def market_analysis_node(
    state: ResearchState
) -> dict:

    analysis_state = {
        **state,
        "evidence": state.get(
            "merged_evidence",
            []
        )
    }
    return market_analyst_agent(analysis_state)


def fact_check_node(
    state: ResearchState
) -> dict:

    verification_state = {
        **state,
        "evidence": state.get(
            "merged_evidence",
            []
        )
    }

    return fact_checker_agent(verification_state)

def report_node(
    state: ResearchState
) -> dict:

    report_state = {
        **state,
        "evidence": state.get(
            "merged_evidence",
            []
        )
    }

    result = report_writer_agent(report_state)
    fact_check = state["fact_check_result"]
    if fact_check.requires_revision:
        result["final_report"].limitations.append(
            "Some claims remained unresolved "
            "after the available research revisions."
        )
    return result


@lru_cache(maxsize=1)
def build_workflow():
    workflow = StateGraph(ResearchState)
    # Register nodes
    workflow.add_node("supervisor",supervisor_agent)
    workflow.add_node("prepare_research",prepare_initial_research)
    workflow.add_node("parallel_researcher",parallel_researcher)
    workflow.add_node("merge_evidence",merge_evidence_node)
    workflow.add_node("market_analyst",market_analysis_node)
    workflow.add_node("data_analyst",data_analyst_agent)
    workflow.add_node("fact_checker",fact_check_node)
    workflow.add_node("revision_planner",prepare_revision)
    workflow.add_node("report_writer",report_node)

    # Initial research
    workflow.add_edge(START,"supervisor"
    )
    workflow.add_edge("supervisor","prepare_research")
    workflow.add_conditional_edges("prepare_research",
        dispatch_researchers,
        [
            "parallel_researcher",
            "merge_evidence"
        ]
    )

    # Merge parallel research results
    workflow.add_edge(
        "parallel_researcher",
        "merge_evidence"
    )
    workflow.add_edge(
        "merge_evidence",
        "market_analyst"
    )

    # Optional data analysis
    workflow.add_conditional_edges(
        "market_analyst",
        route_data_analysis,
        {
            "data_analyst": "data_analyst",
            "fact_checker": "fact_checker"
        }
    )
    workflow.add_edge(
        "data_analyst",
        "fact_checker"
    )

    # Verification and revision routing
    workflow.add_conditional_edges(
        "fact_checker",
        route_after_fact_check,
        {
            "revision_planner": "revision_planner",
            "report_writer": "report_writer"
        }
    )

    workflow.add_conditional_edges(
        "revision_planner",
        dispatch_researchers,
        [
            "parallel_researcher",
            "merge_evidence"
        ]
    )
    workflow.add_edge(
        "report_writer",
        END
    )

    return workflow.compile()


def run_research(
    query: str,
    csv_data: str | None = None
) -> ResearchState:
    request = ResearchRequest(query=query,csv_data=csv_data)
    initial_state: ResearchState = {
        "query": request.query,
        "csv_data": request.csv_data,
        "evidence": [],
        "merged_evidence": [],
        "agent_logs": [],
        "errors": [],
        "revision_count": 0,
        "revision_queries": []
    }
    graph = build_workflow()
    return graph.invoke(
        initial_state,
        config={
            "recursion_limit": 100,
            "max_concurrency": min(
                settings.max_research_tasks,
                5
            )
        }
    )