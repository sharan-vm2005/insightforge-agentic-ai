import logging
import time

from sqlalchemy.orm import Session
from config.settings import settings
from schemas.research import ResearchRequest
from orchestration.workflow import run_research
from backend.database.repository import (
    create_report
)
from backend.database.models import (
    ResearchReport
)


logger = logging.getLogger(__name__)


def execute_research(request: ResearchRequest,db: Session) -> ResearchReport:
    logger.info("Starting research execution")
    start_time = time.perf_counter()

    # Select the execution environment.
    if settings.execution_mode == "local":
        result = run_research(
            query=request.query,
            csv_data=request.csv_data
        )
    elif settings.execution_mode == "agentcore":
        raise NotImplementedError(
            "AWS AgentCore integration "
            "has not been configured yet"
        )
    else:
        raise ValueError("Invalid execution mode")

    execution_time = round(time.perf_counter() - start_time,2)
    report = result["final_report"]
    fact_check = result["fact_check_result"]
    data_analysis = result.get("data_analysis")

    verified_claims = (fact_check.verified_claims)

    total_claims = len(verified_claims)

    supported_claims = sum(
        claim.status == "supported"
        for claim in verified_claims
    )

    support_rate = round(
        supported_claims / total_claims * 100,
        2
    ) if total_claims else 0.0

    errors = result.get("errors",[])
    status = "completed"

    if (
        errors
        or fact_check.requires_revision
        or not total_claims
    ):
        status = "partial"

    evidence = result.get(
        "merged_evidence",
        result.get("evidence", [])
    )

    database_payload = {
        "query": request.query,
        "title": report.title,
        "status": status,
        "execution_mode": (
            settings.execution_mode
        ),
        "execution_time": execution_time,
        "evidence_count": len(evidence),
        "revision_count": result.get(
            "revision_count",
            0
        ),
        "support_rate": support_rate,
        "report_data": report.model_dump(mode="json"),
        "fact_check_data": (fact_check.model_dump(mode="json")),
        "citation_labels": result.get("citation_labels",{}),
        "data_analysis": (
            data_analysis.model_dump(
                mode="json"
            )
            if data_analysis
            else {}
        ),
        "agent_logs": result.get("agent_logs",[]),
        "errors": errors
    }

    saved_report = create_report(
        db=db,
        report_data=database_payload
    )
    logger.info("Research report saved: %s",saved_report.id)
    return saved_report