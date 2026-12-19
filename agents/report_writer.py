import json
import logging
import re

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from config.llm import get_llm
from config.prompts import REPORT_WRITER_PROMPT
from config.retry import invoke_with_retry

from orchestration.state import ResearchState

from schemas.report import (
    FinalReport,
    Citation
)


logger = logging.getLogger(__name__)


def report_writer_agent(state: ResearchState) -> dict:

    query = state.get("query", "")
    fact_check = state.get("fact_check_result")
    data_analysis = state.get("data_analysis")
    evidence = state.get("evidence", [])

    if fact_check is None:
        raise ValueError(
            "Fact checking must run before "
            "report generation"
        )

    supported_claims = [
        claim
        for claim in fact_check.verified_claims
        if claim.status == "supported"
    ]

    unresolved_claims = [
        claim
        for claim in fact_check.verified_claims
        if claim.status != "supported"
    ]

    evidence_map = {
        item.evidence_id: item
        for item in evidence
    }

    # Create readable citation labels.
    evidence_labels = {}
    citation_map = {}

    for claim in supported_claims:
        for evidence_id in claim.evidence_ids:
            if evidence_id not in evidence_map:
                continue

            if evidence_id in evidence_labels:
                continue

            label = f"E{len(evidence_labels) + 1}"
            evidence_labels[evidence_id] = label
            item = evidence_map[evidence_id]
            citation_map[label] = Citation(
                evidence_id=item.evidence_id,
                title=item.title,
                url=item.url
            )

    verified_payload = []

    for claim in supported_claims:
        labels = [
            evidence_labels[evidence_id]
            for evidence_id in claim.evidence_ids
            if evidence_id in evidence_labels
        ]
        if not labels:
            continue

        verified_payload.append({
            "statement": claim.statement,
            "citations": labels
        })

    data_payload = None

    if data_analysis and data_analysis.rows > 0:
        data_payload = {
            "rows": data_analysis.rows,
            "columns": data_analysis.columns,
            "column_names": data_analysis.column_names,
            "metrics": data_analysis.metrics
        }

    report_payload = {
        "research_question": query,
        "supported_claims": verified_payload,
        "csv_analysis": data_payload,
        "unresolved_claim_count": len(
            unresolved_claims
        ),
        "available_citations": {
            label: citation.model_dump(mode="json")
            for label, citation in citation_map.items()
        }
    }

    payload_json = json.dumps(
        report_payload,
        ensure_ascii=False,
        indent=2
    )

    logger.info("Report Writer started")

    try:
        llm = get_llm()
        structured_llm = llm.with_structured_output(
            FinalReport
        )
        messages = [
            SystemMessage(
                content=REPORT_WRITER_PROMPT
            ),
            HumanMessage(
                content=(
                    "Generate the final business "
                    "intelligence report using "
                    "the following verified inputs:\n\n"
                    f"{payload_json}"
                )
            )
        ]

        report = invoke_with_retry(structured_llm,messages)

        # Collect citation labels used in the report.
        report_sections = [
            report.title,
            report.executive_summary,
            report.market_overview,
            report.competitor_analysis,
            report.data_analysis,
            *report.opportunities,
            *report.risks,
            *report.recommendations,
            *report.limitations
        ]

        report_text = "\n".join(report_sections)
        citation_groups = re.findall(
            r"\[((?:E\d+\s*,\s*)*E\d+)\]",
            report_text
        )
        used_labels = list(
            dict.fromkeys(
                label
                for group in citation_groups
                for label in re.findall(r"E\d+", group)
            )
        )

        invalid_labels = [
            label
            for label in used_labels
            if label not in citation_map
        ]

        if invalid_labels:
            raise ValueError(
                "Report contains invalid citations: "
                + ", ".join(invalid_labels)
            )

        if verified_payload and not used_labels:
            raise ValueError(
                "Report contains no inline citations"
            )

        # Preserve application-controlled sources.
        # Never trust LLM-generated source URLs.
        report.citations = [
            citation_map[label]
            for label in used_labels
        ]

        # Store citation labels for rendering later.
        citation_labels = {
            citation_map[label].evidence_id: label
            for label in used_labels
        }

        if unresolved_claims:
            report.limitations.append(
                f"{len(unresolved_claims)} claims "
                "could not be fully verified and "
                "were excluded from the verified inputs."
            )

        if not verified_payload:
            report.limitations.append(
                "Insufficient verified external "
                "evidence was available."
            )

        if data_payload is None:
            report.data_analysis = (
                "No successfully analyfzed CSV "
                "dataset was available."
            )

        return {
            "final_report": report,
            "citation_labels": citation_labels,
            "agent_logs": [
                "Report Writer completed",
                f"Supported claims: {len(verified_payload)}",
                f"Unresolved claims: {len(unresolved_claims)}",
                f"Citations included: {len(report.citations)}"
            ]
        }

    except Exception as exc:
        logger.exception("Report generation failed")
        raise RuntimeError(
            "Report Writer failed to generate "
            "a validated report"
        ) from exc