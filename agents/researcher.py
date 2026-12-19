import logging

from orchestration.state import ResearchState
from schemas.research import ResearchTask
from schemas.evidence import Evidence
from tools.web_search import search_web


logger = logging.getLogger(__name__)

from orchestration.state import ResearchWorkerState


def parallel_researcher(state: ResearchWorkerState) -> dict:
    task = state["task"]
    try:
        evidence = research_task(task)
        return {
            "evidence": evidence,
            "agent_logs": [
                f"Parallel researcher completed "
                f"'{task.title}' with "
                f"{len(evidence)} sources"
            ]
        }
    except Exception as exc:
        logger.exception(
            "Parallel research failed"
        )
        return {
            "evidence": [],
            "agent_logs": [
                f"Parallel researcher failed: "
                f"{task.title}"
            ],
            "errors": [
                f"Task '{task.title}' failed: "
                f"{type(exc).__name__}"
            ]
        }

def research_task(
    task: ResearchTask
) -> list[Evidence]:

    logger.info("Researching task: %s",task.title)
    evidence = search_web(query=task.search_query,task_id=task.task_id)
    return evidence


def researcher_agent(
    state: ResearchState
) -> dict:

    plan = state.get("research_plan")
    if plan is None:
        raise ValueError("Research plan is missing")

    collected_evidence = []
    agent_logs = []
    errors = []

    for task in plan.tasks:
        try:
            evidence = research_task(task)
            collected_evidence.extend(evidence)
            agent_logs.append(
                f"Researcher completed "
                f"'{task.title}' with "
                f"{len(evidence)} sources"
            )
        except Exception as exc:
            logger.exception("Research task failed: %s",task.title)
            errors.append(f"Task '{task.title}' failed: "
                          f"{type(exc).__name__}"
                          )

    return {
        "evidence": collected_evidence,
        "agent_logs": agent_logs,
        "errors": errors
    }