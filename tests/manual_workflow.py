import json
import time

from pathlib import Path

from orchestration.workflow import run_research


def main():

    csv_data = Path(
        "data/Vehicles.csv"
    ).read_text(encoding="utf-8")

    query = (
        "Analyze the Indian electric vehicle "
        "market, identify major competitors "
        "and analyze the uploaded EV sales dataset"
    )

    print("\nSTARTING INSIGHTFORGE WORKFLOW")

    start_time = time.perf_counter()

    result = run_research(
        query=query,
        csv_data=csv_data
    )

    execution_time = (
        time.perf_counter() - start_time
    )

    report = result["final_report"]

    fact_check = result["fact_check_result"]

    print("\nWORKFLOW COMPLETED")

    print(
        f"Execution time: "
        f"{execution_time:.2f} seconds"
    )

    print(
        "Research tasks:",
        len(result["research_plan"].tasks)
    )

    print(
        "Evidence collected:",
        len(result["evidence"])
    )

    print(
        "Claims verified:",
        len(fact_check.verified_claims)
    )

    print(
        "Revision required:",
        fact_check.requires_revision
    )

    print(
        "Revision count:",
        result.get("revision_count", 0)
    )

    print(
        "Citations:",
        len(report.citations)
    )

    print("\nREPORT TITLE")
    print(report.title)

    print("\nEXECUTIVE SUMMARY")
    print(report.executive_summary)

    print("\nDATA ANALYSIS")
    print(report.data_analysis)

    print("\nREFERENCES")

    labels = result.get(
        "citation_labels",
        {}
    )

    for citation in report.citations:

        label = labels.get(
            citation.evidence_id,
            "Unknown"
        )

        print(f"\n[{label}] {citation.title}")
        print(citation.url)

    print("\nAGENT LOGS")

    for log in result.get("agent_logs", []):
        print("-", log)

    print("\nERRORS")
    print(result.get("errors", []))

    output_dir = Path("storage/reports")

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = (
        output_dir / "workflow_report.json"
    )

    output = {
        "query": query,
        "execution_time_seconds": execution_time,
        "report": report.model_dump(mode="json"),
        "citation_labels": labels,
        "fact_check": fact_check.model_dump(
            mode="json"
        ),
        "agent_logs": result.get(
            "agent_logs", []
        ),
        "errors": result.get("errors", [])
    }

    output_path.write_text(
        json.dumps(
            output,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("\nREPORT SAVED TO:")
    print(output_path)


if __name__ == "__main__":
    main()