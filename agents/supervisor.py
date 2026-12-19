import logging

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from config.llm import get_llm
from config.retry import invoke_with_retry
from config.settings import settings
from config.prompts import SUPERVISOR_PROMPT

from schemas.research import ResearchPlan
from orchestration.state import ResearchState


logger = logging.getLogger(__name__)


def supervisor_agent(
    state: ResearchState
) -> dict:

    query = state.get("query", "").strip()

    if not query:
        raise ValueError("Research query is missing")

    has_csv = bool(state.get("csv_data"))
    logger.info("Supervisor started")
    llm = get_llm()
    structured_llm = llm.with_structured_output(ResearchPlan)

    system_prompt = SUPERVISOR_PROMPT.format(
        max_tasks=settings.max_research_tasks
    )

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(
            content=(
                f"Research question: {query}\n"
                f"CSV dataset available: {has_csv}"
            )
        )
    ]

    try:
        research_plan = invoke_with_retry(structured_llm,messages)
        research_plan.tasks = research_plan.tasks[
            :settings.max_research_tasks
        ]

        research_plan.requires_data_analysis = (
            has_csv
            and research_plan.requires_data_analysis
        )
        task_count = len(research_plan.tasks)
        logger.info("Supervisor generated %d tasks",task_count)

        return {
            "research_plan": research_plan,
            "revision_count": 0,
            "agent_logs": [
                f"Supervisor generated "
                f"{task_count} research tasks"
            ]
        }
    except Exception as exc:
        logger.exception("Supervisor execution failed")
        raise RuntimeError(
            "Supervisor failed to generate "
            "research plan"
        ) from exc