from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver


class BookingApprovalState(TypedDict):
    movie: str
    theatre: str
    seats: list[str]
    total_amount: int
    approval_status: str
    message: str


def human_approval(state: BookingApprovalState):

    while True:

        print("\n--- Human Approval Required ---")

        decision = interrupt({
            "message": "Do you want to confirm this booking?",
            "movie": state["movie"],
            "theatre": state["theatre"],
            "seats": state["seats"],
            "total_amount": state["total_amount"]
        })

        decision = decision.strip().lower()

        if decision == "confirm":
            return {
                "approval_status": "confirmed",
                "message": "User approved the booking."
            }

        elif decision == "cancel":
            return {
                "approval_status": "cancelled",
                "message": "User cancelled the booking."
            }

        else:
            decision = interrupt({
                "message": "Invalid response. Please enter confirm or cancel."
            })


# Create the graph
graph = StateGraph(BookingApprovalState)

# Register the approval node
graph.add_node("human_approval", human_approval)

# Connect the graph
graph.add_edge(START, "human_approval")
graph.add_edge("human_approval", END)

# Configure checkpointer
checkpointer = InMemorySaver()

# Compile graph with checkpointer
app = graph.compile(checkpointer=checkpointer)



if __name__ == "__main__":

    initial_state = {
        "movie": "Avatar",
        "theatre": "PVR Cinemas",
        "seats": ["A4", "A5"],
        "total_amount": 500,
        "approval_status": "pending",
        "message": ""
    }

    config = {
        "configurable": {
            "thread_id": "booking_101"
        }
    }

    # Start the workflow
    result = app.invoke(initial_state, config=config)

    # Keep resuming whenever the graph pauses
    while "__interrupt__" in result:

        print("\n--- Graph Paused ---")
        print(result["__interrupt__"])

        decision = input(
            "\nEnter confirm or cancel: "
        ).strip().lower()

        result = app.invoke(
            Command(resume=decision),
            config=config
        )

    print("\n--- Final Workflow Result ---")
    print(result)
