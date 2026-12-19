from agents.supervisor import supervisor_agent


def main():

    state = {
        "query": (
            "Analyze the Indian electric vehicle "
            "market, identify major competitors "
            "and recommend market entry opportunities"
        ),
        "csv_data": None
    }

    result = supervisor_agent(state)
    plan = result["research_plan"]
    print("\nRESEARCH OBJECTIVE")
    print(plan.objective)
    print("\nRESEARCH TASKS")

    for index, task in enumerate(
        plan.tasks,
        start=1
    ):
        print(f"\nTask {index}")
        print(f"ID: {task.task_id}")
        print(f"Title: {task.title}")
        print(f"Description: {task.description}")
        print(f"Search query: {task.search_query}")
        print(f"Priority: {task.priority}")

    print("\nRequires data analysis:")
    print(plan.requires_data_analysis)

    print("\nFULL STRUCTURED OUTPUT")
    print(plan.model_dump_json(indent=2))


if __name__ == "__main__":
    main()