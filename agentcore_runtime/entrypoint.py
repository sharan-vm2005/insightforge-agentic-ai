import logging
import time

from bedrock_agentcore.runtime import BedrockAgentCoreApp
from agentcore_runtime.secret_loader import load_credentials


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | "
           "%(name)s | %(message)s"
)

logger = logging.getLogger(__name__)

app = BedrockAgentCoreApp()


@app.entrypoint
def invoke(payload, context=None):
    logger.info("AgentCore invocation received")
    start_time = time.perf_counter()

    try:
        if not isinstance(payload, dict):
            return {
                "status": "error",
                "message": "Payload must be a JSON object"
            }

        action = payload.get("action", "research")

        # Credential configuration test
        if action == "check_config":
            load_credentials()
            return {
                "status": "success",
                "application": "InsightForge",
                "runtime": "AgentCore",
                "credentials_configured": True
            }

        if action != "research":
            return {
                "status": "error",
                "message": "Unsupported action"
            }

        query = payload.get("query")
        csv_data = payload.get("csv_data")

        if not isinstance(query, str) or not query.strip():
            return {
                "status": "error",
                "message": "A research query is required"
            }

        if csv_data is not None and not isinstance(csv_data, str):
            return {
                "status": "error",
                "message": "csv_data must be a string"
            }

        query = query.strip()

        # Load credentials before importing the workflow
        load_credentials()
        from orchestration.workflow import run_research
        logger.info("Starting InsightForge research workflow")
        result = run_research(
            query=query,
            csv_data=csv_data
        )
        execution_time = time.perf_counter() - start_time
        report = result.get("final_report")
        fact_check = result.get("fact_check_result")
        research_plan = result.get("research_plan")

        errors = result.get("errors", [])

        if report is None or fact_check is None:
            logger.error("Workflow returned an incomplete report")
            return {
                "status": "error",
                "message": "Workflow did not produce a complete report",
                "execution_time_seconds": round(execution_time, 2)
            }

        has_warnings = bool(
            errors or fact_check.requires_revision
        )

        response = {
            "status": "completed_with_warnings" if has_warnings else "success",
            "query": query,
            "execution_time_seconds": round(
                execution_time, 2
            ),
            "metrics": {
                "research_tasks": (
                    len(research_plan.tasks)
                    if research_plan is not None
                    else 0
                ),
                "evidence_collected": len(result.get("evidence", [])),
                "claims_verified": len(fact_check.verified_claims),
                "revision_required": (fact_check.requires_revision),
                "revision_count": result.get("revision_count", 0),
                "citations": len(report.citations)
            },
            "report": report.model_dump(mode="json"),
            "citation_labels": result.get("citation_labels", {}),
            "fact_check": fact_check.model_dump(mode="json"),
            "agent_logs": result.get("agent_logs", []),
            "errors": errors
        }

        logger.info("Research completed in %.2f seconds",execution_time)
        return response

    except Exception as exc:
        logger.error(
            "Research invocation failed: %s",
            type(exc).__name__
        )
        return {
            "status": "error",
            "message": "InsightForge research execution failed",
            "error_type": type(exc).__name__
        }


if __name__ == "__main__":
    logger.info("Starting InsightForge AgentCore Runtime")
    app.run()