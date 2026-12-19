from pathlib import Path

from agents.supervisor import supervisor_agent
from agents.researcher import researcher_agent
from agents.market_analyst import market_analyst_agent
from agents.data_analyst import data_analyst_agent
from agents.fact_checker import fact_checker_agent
from agents.report_writer import report_writer_agent


def main():

    csv_data = Path(
        "data/Vehicles.csv"
    ).read_text(encoding="utf-8")

    state = {
        "query": (
            "Analyze the Indian electric vehicle "
            "market, identify major competitors "
            "and analyze the uploaded EV sales dataset"
        ),
        "csv_data": csv_data,
        "agent_logs": [],
        "errors": []
    }

    agents = [
        ("Supervisor", supervisor_agent),
        ("Researcher", researcher_agent),
        ("Market Analyst", market_analyst_agent),
        ("Data Analyst", data_analyst_agent),
        ("Fact Checker", fact_checker_agent),
        ("Report Writer", report_writer_agent)
    ]

    for name, agent in agents:

        print(f"\nRUNNING {name.upper()}")

        result = agent(state)

        state["agent_logs"].extend(
            result.pop("agent_logs", [])
        )

        state["errors"].extend(
            result.pop("errors", [])
        )

        state.update(result)

        if name == "Supervisor":

            # Limit search API usage.
            state["research_plan"].tasks = (
                state["research_plan"].tasks[:2]
            )

    report = state["final_report"]

    print("\n" + "=" * 60)
    print(report.title)
    print("=" * 60)

    print("\nEXECUTIVE SUMMARY")
    print(report.executive_summary)

    print("\nMARKET OVERVIEW")
    print(report.market_overview)

    print("\nCOMPETITOR ANALYSIS")
    print(report.competitor_analysis)

    print("\nDATA ANALYSIS")
    print(report.data_analysis)

    sections = {
        "OPPORTUNITIES": report.opportunities,
        "RISKS": report.risks,
        "RECOMMENDATIONS": report.recommendations,
        "LIMITATIONS": report.limitations
    }

    for title, items in sections.items():

        print(f"\n{title}")

        for item in items:
            print("-", item)

    print("\nREFERENCES")

    labels = state.get("citation_labels", {})

    for citation in report.citations:

        label = labels.get(
            citation.evidence_id,
            "Unknown"
        )

        print(f"\n[{label}] {citation.title}")
        print(citation.url)

    print("\nAGENT EXECUTION LOGS")

    for log in state["agent_logs"]:
        print(log)

    print("\nERRORS")
    print(state["errors"])

    # Save the generated report locally.
    output_dir = Path("storage/reports")

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = (
        output_dir / "sample_report.json"
    )

    output_path.write_text(
        report.model_dump_json(indent=2),
        encoding="utf-8"
    )

    print("\nREPORT SAVED TO:")
    print(output_path)


if __name__ == "__main__":
    main()