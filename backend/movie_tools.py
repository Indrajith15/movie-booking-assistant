
from database import get_connection
from psycopg.rows import dict_row


def search_movies(genre: str):
    if not isinstance(genre, str):
        raise ValueError("Genre must be a string.")

    if genre.lower() in ["science fiction", "science-fiction", "sci fi"]:
        genre = "Sci-Fi"

    if not genre or not genre.strip():
        raise ValueError("Genre cannot be empty")

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT id, title, genre, year
                FROM movies
                WHERE genre ILIKE %s
                ORDER BY id
                """,
                (f"%{genre}%",)
            )

            movies = cursor.fetchall()

    return movies


def find_showtimes(movie_title: str):
    if not isinstance(movie_title, str):
        raise ValueError("Movie title must be a string.")

    movie_title = movie_title.strip()

    if not movie_title:
        raise ValueError("Movie title cannot be empty.")

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT
                    movies.title,
                    theatres.name AS theatre_name,
                    theatres.location,
                    showtimes.show_date,
                    showtimes.show_time
                FROM showtimes
                JOIN movies
                    ON showtimes.movie_id = movies.id
                JOIN theatres
                    ON showtimes.theatre_id = theatres.id
                WHERE movies.title ILIKE %s
                ORDER BY showtimes.show_date, showtimes.show_time
                """,
                (f"%{movie_title}%",)
            )

            showtimes = cursor.fetchall()

    return showtimes
