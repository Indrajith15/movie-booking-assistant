from typing import TypedDict

from langgraph.graph import StateGraph, START, END

class WorkflowState(TypedDict):
    text: str
    word_count: int
    message: str
    summary: str


def convert_to_uppercase(state: WorkflowState):
    print("Executing uppercase node...")
    print("Input state:", state)
    return {
        "text": state["text"].upper()
    }
    

def count_words(state: WorkflowState):
    word_count = len(state["text"].split())
    print("Executing word counter node...")
    print("Input state:", state)

    return {
        "word_count": word_count
    }


def add_message(state: WorkflowState):
    return {
        "message": "Text processing completed successfully"
    }


def add_summary(state: WorkflowState):
    return {
        "summary": f"Processed {state['word_count']} words successfully."
    }



graph = StateGraph(WorkflowState)

graph.add_node("uppercase", convert_to_uppercase)
graph.add_node("word_counter", count_words)
graph.add_node("add_message", add_message)
graph.add_node("add_summary", add_summary)

graph.add_edge(START, "uppercase")
graph.add_edge("uppercase", "word_counter")
graph.add_edge("word_counter", "add_message")
graph.add_edge("add_message", "add_summary")
graph.add_edge("add_summary", END)


app = graph.compile()

result = app.invoke({
    "text": "I am learning LangGraph",
    "word_count": 0,
    "message": "",
    "summary": ""
})

print(result)