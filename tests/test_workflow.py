from config.settings import settings

from orchestration.routing import (
    route_after_fact_check,
    prepare_revision,
    dispatch_researchers
)

from schemas.evidence import FactCheckResult

from schemas.research import ResearchTask


def test_supported_claims_finish():
    state = {
        "fact_check_result": FactCheckResult(
            requires_revision=False
        ),

        "revision_count": 0
    }

    assert (
        route_after_fact_check(state)
        == "report_writer"
    )


def test_uncertain_claims_trigger_revision(
    monkeypatch
):

    monkeypatch.setattr(
        settings,
        "max_research_revisions",
        2
    )

    state = {
        "fact_check_result": FactCheckResult(
            requires_revision=True,
            revision_queries=["Verify EV sales"]
        ),

        "revision_count": 0
    }

    assert (
        route_after_fact_check(state)
        == "revision_planner"
    )


def test_revision_limit_is_enforced():

    state = {
        "fact_check_result": FactCheckResult(
            requires_revision=True,
            revision_queries=["Verify EV sales"]
        ),

        "revision_count": (
            settings.max_research_revisions
        )
    }

    assert (
        route_after_fact_check(state)
        == "report_writer"
    )


def test_revision_counter_increases():

    state = {
        "revision_count": 0,

        "revision_queries": [
            "Verify EV sales"
        ]
    }

    result = prepare_revision(state)

    assert result["revision_count"] == 1

    assert len(
        result["active_tasks"]
    ) == 1


def test_parallel_worker_dispatch():

    tasks = [
        ResearchTask(
            title=f"Task {index}",
            description="Research EV market",
            search_query=f"EV market {index}"
        )

        for index in range(3)
    ]

    result = dispatch_researchers({
        "active_tasks": tasks
    })

    assert len(result) == 3

    assert all(
        worker.node == "parallel_researcher"
        for worker in result
    )