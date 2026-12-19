from agents.supervisor import supervisor_agent
from agents.researcher import researcher_agent
from agents.market_analyst import market_analyst_agent
from agents.fact_checker import fact_checker_agent


def main():

    state = {
        "query": (
            "Analyze the Indian electric vehicle "
            "market and identify major competitors"
        ),
        "csv_data": None
    }

    print("\n1. RUNNING SUPERVISOR")
    state.update(supervisor_agent(state))

    state["research_plan"].tasks = (
        state["research_plan"].tasks[:2]
    )

    print("\n2. RUNNING RESEARCHER")
    state.update(researcher_agent(state))

    print(
        "Sources collected:",
        len(state["evidence"])
    )

    print("\n3. RUNNING MARKET ANALYST")
    state.update(market_analyst_agent(state))

    print("\n4. RUNNING FACT CHECKER")

    result = fact_checker_agent(state)

    fact_check = result["fact_check_result"]

    print("\nVERIFIED CLAIMS")

    for index, claim in enumerate(
        fact_check.verified_claims,
        start=1
    ):

        print(f"\nClaim {index}")
        print("Statement:", claim.statement)
        print("Status:", claim.status)
        print("Explanation:", claim.explanation)
        print("Evidence IDs:", claim.evidence_ids)

    print("\nREVISION REQUIRED")
    print(fact_check.requires_revision)

    print("\nREVISION QUERIES")

    for query in fact_check.revision_queries:
        print("-", query)

    print("\nAGENT LOGS")

    for log in result["agent_logs"]:
        print(log)

    print("\nERRORS")
    print(result.get("errors", []))

    print("\nFULL STRUCTURED OUTPUT")
    print(fact_check.model_dump_json(indent=2))


if __name__ == "__main__":
    main()