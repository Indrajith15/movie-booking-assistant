import operator
from typing import Annotated, TypedDict

from langgraph.graph import StateGraph, START, END


class MovieState(TypedDict):
    movies: Annotated[list[str], operator.add]


def action_movies(state: MovieState):
    print("Action agent executing...")

    return {
        "movies": ["The Dark Knight", "Mad Max"]
    }


def scifi_movies(state: MovieState):
    print("Sci-Fi agent executing...")

    return {
        "movies": ["Interstellar", "Inception"]
    }


graph = StateGraph(MovieState)

graph.add_node("action_movies", action_movies)
graph.add_node("scifi_movies", scifi_movies)

graph.add_edge(START, "action_movies")
graph.add_edge(START, "scifi_movies")

graph.add_edge("action_movies", END)
graph.add_edge("scifi_movies", END)

app = graph.compile()

result = app.invoke({
    "movies": []
})

print("Final movie list:", result["movies"])