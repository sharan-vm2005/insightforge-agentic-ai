import json
import logging
from uuid import uuid4

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from config.llm import get_llm
from config.prompts import MARKET_ANALYST_PROMPT
from config.retry import invoke_with_retry

from orchestration.state import ResearchState
from schemas.report import MarketAnalysis


logger = logging.getLogger(__name__)


def market_analyst_agent(
    state: ResearchState
) -> dict:

    query = state.get("query", "")
    evidence = state.get("evidence", [])

    if not evidence:

        analysis = MarketAnalysis(
            market_overview=(
                "Insufficient research evidence "
                "to generate market analysis."
            )
        )

        return {
            "market_analysis": analysis,
            "agent_logs": [
                "Market Analyst skipped: no evidence"
            ],
            "errors": [
                "Market analysis has no research evidence"
            ]
        }

    logger.info("Market Analyst started with %d sources",len(evidence))

    # Prepare structured evidence for the LLM
    evidence_payload = []

    for item in evidence:
        evidence_payload.append({
            "evidence_id": item.evidence_id,
            "task_id": item.task_id,
            "title": item.title,
            "url": item.url,
            "content": item.content,
            "relevance_score": item.relevance_score
        })

    evidence_json = json.dumps(
        evidence_payload,
        ensure_ascii=False,
        indent=2
    )

    llm = get_llm()
    structured_llm = llm.with_structured_output(MarketAnalysis)

    messages = [
        SystemMessage(content=MARKET_ANALYST_PROMPT),
        HumanMessage(
            content=(
                f"Research question:\n{query}\n\n"
                f"Collected evidence:\n{evidence_json}"
            )
        )
    ]

    try:
        analysis = invoke_with_retry(structured_llm,messages)
        # Validate referenced evidence IDs
        valid_ids = {
            item.evidence_id
            for item in evidence
        }
        invalid_reference_count = 0

        for claim in analysis.claims:
            # Generate application-controlled IDs
            claim.claim_id = str(uuid4())
            original_ids = claim.evidence_ids
            claim.evidence_ids = list(
                dict.fromkeys(
                    evidence_id
                    for evidence_id in original_ids
                    if evidence_id in valid_ids
                )
            )

            invalid_reference_count += sum(
                evidence_id not in valid_ids
                for evidence_id in original_ids
            )

        logger.info("Market Analyst generated %d claims",len(analysis.claims))
        logs = [
            "Market Analyst completed",
            f"Generated {len(analysis.claims)} claims",
            f"Analyzed {len(evidence)} sources"
        ]

        if invalid_reference_count:
            logs.append(
                f"Removed {invalid_reference_count} "
                "invalid evidence references"
            )
        return {
            "market_analysis": analysis,
            "agent_logs": logs
        }

    except Exception as exc:
        logger.exception("Market Analyst failed")
        raise RuntimeError("Market analysis failed") from exc