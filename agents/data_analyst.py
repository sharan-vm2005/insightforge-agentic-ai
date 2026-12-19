import json
import logging

from pydantic import BaseModel, Field

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from config.llm import get_llm
from config.prompts import DATA_ANALYST_PROMPT
from config.retry import invoke_with_retry

from orchestration.state import ResearchState
from schemas.report import DataAnalysis
from tools.csv_analyzer import analyze_csv

logger = logging.getLogger(__name__)


class DataInterpretation(BaseModel):
    summary: str
    insights: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


def data_analyst_agent(
        state: ResearchState
) -> dict:
    query = state.get("query", "")
    csv_data = state.get("csv_data")

    if not csv_data or not csv_data.strip():
        return {
            "data_analysis": DataAnalysis(
                summary="No CSV dataset provided."
            ),
            "agent_logs": [
                "Data Analyst skipped: no CSV"
            ]
        }

    logger.info("Data Analyst started")
    # Step 1: Perform deterministic calculations
    try:
        analysis = analyze_csv(csv_data)
    except ValueError as exc:
        return {
            "data_analysis": DataAnalysis(
                summary="CSV analysis failed."
            ),
            "agent_logs": [
                "Data Analyst rejected invalid CSV"
            ],
            "errors": [str(exc)]
        }

    # Step 2: Ask the LLM to interpret results
    metrics_json = json.dumps(
        analysis.metrics,
        ensure_ascii=False,
        indent=2
    )

    try:
        llm = get_llm()
        structured_llm = llm.with_structured_output(DataInterpretation)
        messages = [
            SystemMessage(
                content=DATA_ANALYST_PROMPT
            ),
            HumanMessage(
                content=(
                    f"Research question:\n{query}\n\n"
                    f"Calculated metrics:\n{metrics_json}"
                )
            )
        ]

        interpretation = invoke_with_retry(structured_llm,messages)

        # Preserve original calculated metrics
        analysis.summary = (
                analysis.summary
                + "\n\nBusiness interpretation:\n"
                + interpretation.summary
        )
        analysis.insights.extend(
            interpretation.insights
        )
        analysis.insights.extend([
            f"Limitation: {item}"
            for item in interpretation.limitations
        ])
        return {
            "data_analysis": analysis,
            "agent_logs": [
                "Data Analyst completed",
                f"Analyzed {analysis.rows} rows",
                "Generated business interpretation"
            ]
        }

    except Exception as exc:
        logger.exception("Data interpretation failed")
        # Preserve calculated statistics
        # even if the LLM fails.
        return {
            "data_analysis": analysis,
            "agent_logs": [
                "CSV calculations completed",
                "AI interpretation unavailable"
            ],
            "errors": [
                f"Data interpretation failed: "
                f"{type(exc).__name__}"
            ]
        }
