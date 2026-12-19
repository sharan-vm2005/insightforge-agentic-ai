from agents.supervisor import supervisor_agent
from agents.researcher import researcher_agent


def main():

    state = {
        "query": (
            "Analyze the Indian electric vehicle "
            "market and identify major competitors"
        ),
        "csv_data": None
    }

    supervisor_result = supervisor_agent(state)

    state.update(supervisor_result)

    print("\nRESEARCH PLAN GENERATED")

    plan = state["research_plan"]

    # Limit this manual test to two tasks
    # to conserve Tavily API credits.
    plan.tasks = plan.tasks[:2]

    for task in plan.tasks:
        print(f"- {task.title}")

    print("\nSTARTING WEB RESEARCH")

    researcher_result = researcher_agent(
        state
    )

    evidence = researcher_result["evidence"]

    print(f"\nTotal sources: {len(evidence)}")

    for index, item in enumerate(
        evidence,
        start=1
    ):

        print(f"\nSource {index}")
        print(f"Title: {item.title}")
        print(f"URL: {item.url}")
        print(f"Task ID: {item.task_id}")
        print(f"Score: {item.relevance_score}")

    print("\nAGENT LOGS")

    for log in researcher_result["agent_logs"]:
        print(log)

    print("\nERRORS")
    print(researcher_result["errors"])


if __name__ == "__main__":
    main()