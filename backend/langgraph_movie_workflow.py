
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from movie_tools import search_movies, find_showtimes


# 1. Define graph state
class BookingState(TypedDict):
    genre: str
    selected_movie: str
    movies: list[dict]
    showtimes: list[dict]
    message: str


# 2. Movie discovery node
def movie_discovery(state: BookingState):
    print("\n--- Movie Discovery Node ---")

    movies = search_movies(state["genre"])

    print("Movies returned:", movies)

    return {
        "movies": movies
    }


# 3. Showtime discovery node
def showtime_discovery(state: BookingState):
    print("\n--- Showtime Discovery Node ---")

    showtimes = find_showtimes(state["selected_movie"])

    print("Showtimes returned:", showtimes)

    return {
        "showtimes": showtimes,
        "message": "Showtime search completed."
    }


# 4. Conditional router
def route_after_movie_search(state: BookingState):

    if not state["movies"]:
        return "no_movies"

    selected_movie = state["selected_movie"].strip()

    if not selected_movie:
        return "missing_selection"

    available_titles = [
        movie["title"].casefold()
        for movie in state["movies"]
    ]

    if selected_movie.casefold() not in available_titles:
        return "invalid_selection"

    return "selected"


# 5. No movies handler
def handle_no_movies(state: BookingState):
    print("\n--- No Results Node ---")

    return {
        "message": f"Sorry, no {state['genre']} movies were found."
    }


# 6. Missing selection handler
def handle_missing_selection(state: BookingState):
    print("\n--- Missing Selection Node ---")

    return {
        "message": "Please select a movie before searching for showtimes."
    }


# 7. Invalid selection handler
def handle_invalid_selection(state: BookingState):
    print("\n--- Invalid Selection Node ---")

    return {
        "message": (
            "That movie was not in the search results. "
            "Please select an available movie."
        )
    }


# 8. Create graph
graph = StateGraph(BookingState)


# 9. Register nodes
graph.add_node("movie_discovery", movie_discovery)
graph.add_node("showtime_discovery", showtime_discovery)
graph.add_node("handle_no_movies", handle_no_movies)
graph.add_node("handle_missing_selection", handle_missing_selection)
graph.add_node("handle_invalid_selection", handle_invalid_selection)


# 10. Connect graph
graph.add_edge(START, "movie_discovery")

graph.add_conditional_edges(
    "movie_discovery",
    route_after_movie_search,
    {
        "selected": "showtime_discovery",
        "no_movies": "handle_no_movies",
        "missing_selection": "handle_missing_selection",
        "invalid_selection": "handle_invalid_selection"
    }
)


# 11. Connect destination nodes to END
graph.add_edge("showtime_discovery", END)
graph.add_edge("handle_no_movies", END)
graph.add_edge("handle_missing_selection", END)
graph.add_edge("handle_invalid_selection", END)


# 12. Compile graph
app = graph.compile()


# 13. Execute graph
if __name__ == "__main__":

    initial_state = {
        "genre": "Adventure",
        "selected_movie": "",
        "movies": [],
        "showtimes": [],
        "message": ""
    }

    result = app.invoke(initial_state)

    print("\n--- Final Workflow State ---")
    print(result)
