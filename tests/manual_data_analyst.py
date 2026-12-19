from pathlib import Path

from agents.data_analyst import data_analyst_agent


def main():

    csv_data = Path(
        "data/Vehicles.csv"
    ).read_text(encoding="utf-8")

    state = {
        "query": (
            "Analyze EV sales performance "
            "and identify business insights"
        ),
        "csv_data": csv_data
    }

    print("\nRUNNING DATA ANALYST")

    result = data_analyst_agent(state)

    analysis = result["data_analysis"]

    print("\nDATASET SUMMARY")
    print(analysis.summary)

    print("\nBUSINESS INSIGHTS")

    for insight in analysis.insights:
        print("-", insight)

    print("\nAGENT LOGS")
    print(result["agent_logs"])

    print("\nERRORS")
    print(result.get("errors", []))

    print("\nFULL STRUCTURED OUTPUT")
    print(analysis.model_dump_json(indent=2))


if __name__ == "__main__":
    main()