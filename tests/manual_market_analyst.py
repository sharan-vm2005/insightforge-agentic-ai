from agents.supervisor import supervisor_agent
from agents.researcher import researcher_agent
from agents.market_analyst import market_analyst_agent


def main():

    state = {
        "query": (
            "Analyze the Indian electric vehicle "
            "market and identify major competitors"
        ),
        "csv_data": None
    }

    print("\n1. RUNNING SUPERVISOR")

    state.update(
        supervisor_agent(state)
    )

    # Limit API usage during testing
    state["research_plan"].tasks = (
        state["research_plan"].tasks[:2]
    )

    print("\n2. RUNNING RESEARCHER")

    state.update(
        researcher_agent(state)
    )

    print(
        "Sources collected:",
        len(state["evidence"])
    )

    print("\n3. RUNNING MARKET ANALYST")

    result = market_analyst_agent(state)

    analysis = result["market_analysis"]

    print("\nMARKET OVERVIEW")
    print(analysis.market_overview)

    print("\nCOMPETITORS")
    for item in analysis.competitors:
        print("-", item)

    print("\nTRENDS")
    for item in analysis.trends:
        print("-", item)

    print("\nOPPORTUNITIES")
    for item in analysis.opportunities:
        print("-", item)

    print("\nRISKS")
    for item in analysis.risks:
        print("-", item)

    print("\nFACTUAL CLAIMS")

    for claim in analysis.claims:

        print("\nClaim:", claim.statement)
        print("Evidence IDs:", claim.evidence_ids)

    print("\nAGENT LOGS")
    print(result["agent_logs"])

    print("\nFULL STRUCTURED OUTPUT")
    print(analysis.model_dump_json(indent=2))


if __name__ == "__main__":
    main()