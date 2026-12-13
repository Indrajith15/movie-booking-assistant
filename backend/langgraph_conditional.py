from typing import TypedDict

from langgraph.graph import StateGraph, START, END


class MovieState(TypedDict):
    genre: str
    movies: list[str]
    message: str


def search_movies(state: MovieState):
    genre = state["genre"]

    if genre == "Adventure":
        movies = ["Avatar", "Jumanji"]
    else:
        movies = []

    return {
        "movies": movies
    }


def route_after_search(state: MovieState):
    if state["movies"]:
        return "found"

    return "not_found"


def show_results(state: MovieState):
    print("Movies found:", state["movies"])

    return {
        "message": "Here are your available movies."
    }



def no_results(state: MovieState):
    print("No movies found for:", state["genre"])

    return {
        "message": "Sorry, no movies were found for this genre."
    }




graph = StateGraph(MovieState)

graph.add_node("movie_search", search_movies)
graph.add_node("show_results", show_results)
graph.add_node("no_results", no_results)


graph.add_edge(START, "movie_search")

graph.add_conditional_edges(
    "movie_search",
    route_after_search,
    {
        "found": "show_results",
        "not_found": "no_results"
    }
)

graph.add_edge("show_results", END)
graph.add_edge("no_results", END)


app = graph.compile()

result = app.invoke({
    "genre": "Comedy",
    "movies": [],
    "message": ""
})

print("Final state:", result)