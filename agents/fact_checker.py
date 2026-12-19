import json
import logging

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from config.llm import get_llm
from config.retry import invoke_with_retry
from config.settings import settings
from config.prompts import FACT_CHECKER_PROMPT
from orchestration.state import ResearchState
from schemas.evidence import (
    FactCheckResult,
    VerifiedClaim
)
from tools.evidence_validator import (
    validate_fact_check
)

logger = logging.getLogger(__name__)


def fact_checker_agent(
    state: ResearchState
) -> dict:

    market_analysis = state.get("market_analysis")
    evidence = state.get("evidence", [])

    if market_analysis is None:
        raise ValueError(
            "Market analysis is missing"
        )

    claims = market_analysis.claims
    if not claims:
        return {
            "fact_check_result": FactCheckResult(),
            "revision_queries": [],
            "agent_logs": [
                "Fact Checker: no claims to verify"
            ],
            "errors": [
                "No factual claims available"
            ]
        }

    logger.info("Fact Checker started with %d claims",len(claims))
    evidence_map = {
        item.evidence_id: item
        for item in evidence
    }

    verification_payload = []
    for claim in claims:
        referenced_evidence = [
            evidence_map[evidence_id].model_dump(
                mode="json"
            )
            for evidence_id in claim.evidence_ids
            if evidence_id in evidence_map
        ]
        verification_payload.append({
            "claim": claim.model_dump(
                mode="json"
            ),
            "referenced_evidence": referenced_evidence
        })
    payload_json = json.dumps(
        verification_payload,
        ensure_ascii=False,
        indent=2
    )
    errors = []
    try:
        llm = get_llm()
        structured_llm = llm.with_structured_output(
            FactCheckResult
        )
        messages = [
            SystemMessage(
                content=FACT_CHECKER_PROMPT
            ),

            HumanMessage(
                content=(
                    "Verify the following claims "
                    "against their referenced evidence:\n\n"
                    f"{payload_json}"
                )
            )
        ]

        raw_result = invoke_with_retry(
            structured_llm,
            messages
        )

        result = validate_fact_check(
            claims=claims,
            evidence=evidence,
            result=raw_result
        )

    except Exception as exc:
        logger.exception("Fact Checker execution failed")
        # Fail safely: never approve claims
        # when verification fails.
        result = FactCheckResult(
            verified_claims=[
                VerifiedClaim(claim_id=claim.claim_id,statement=claim.statement,
                    status="uncertain",evidence_ids=[],explanation=(
                        "Automated verification failed."
                    )
                )
                for claim in claims
            ],
            requires_revision=True,
            revision_queries=[
                claim.statement[:300]
                for claim in claims
            ]
        )
        errors.append(
            f"Fact Checker failed: "
            f"{type(exc).__name__}"
        )
    result.revision_queries = (result.revision_queries[:settings.max_research_tasks])
    status_counts = {
        "supported": 0,
        "unsupported": 0,
        "contradicted": 0,
        "uncertain": 0
    }

    for claim in result.verified_claims:
        status_counts[claim.status] += 1

    total_claims = len(
        result.verified_claims
    )
    supported_claims = status_counts[
        "supported"
    ]
    support_rate = (
        supported_claims / total_claims * 100
        if total_claims
        else 0
    )
    return {
        "fact_check_result": result,
        "revision_queries": (
            result.revision_queries
        ),
        "agent_logs": [
            "Fact Checker completed",
            f"Claims checked: {total_claims}",
            f"Supported: {status_counts['supported']}",
            f"Unsupported: {status_counts['unsupported']}",
            f"Contradicted: {status_counts['contradicted']}",
            f"Uncertain: {status_counts['uncertain']}",
            f"Support rate: {support_rate:.2f}%",
            f"Revision required: {result.requires_revision}"
        ],

        "errors": errors
    }