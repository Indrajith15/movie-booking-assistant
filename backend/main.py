
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from psycopg.rows import dict_row
from typing import Literal
from datetime import date

from database import get_connection


app = FastAPI()


# =====================================
# PYDANTIC MODELS
# =====================================

class MovieCreate(BaseModel):
    title: str
    genre: str
    year: int


class MovieResponse(BaseModel):
    message: str
    movie: MovieCreate


class MovieDBItem(BaseModel):
    id: int
    title: str
    genre: str | None
    year: int | None


class MovieDBListResponse(BaseModel):
    movies: list[MovieDBItem]


class SeatItem(BaseModel):
    seat_number: str
    status: str


class SeatListResponse(BaseModel):
    showtime_id: int
    seats: list[SeatItem]


class SeatReservationRequest(BaseModel):
    seat_number: str


class SeatReservationResponse(BaseModel):
    message: str
    showtime_id: int
    seat_number: str
    status: str


class BookingCreateRequest(BaseModel):
    showtime_id: int
    seat_numbers: list[str]


class BookingResponse(BaseModel):
    message: str
    booking_id: int
    showtime_id: int
    seat_numbers: list[str]
    total_amount: float
    booking_status: str


class PaymentRequest(BaseModel):
    outcome: Literal["success", "failed"]


class PaymentResponse(BaseModel):
    message: str
    booking_id: int
    payment_id: int
    payment_status: str
    booking_status: str


class CancellationResponse(BaseModel):
    message: str
    booking_id: int
    booking_status: str


# =====================================
# CORS CONFIGURATION
# =====================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =====================================
# MOVIE ENDPOINTS
# =====================================

@app.get("/movies")
def get_movies():
    return [
        {
            "id": 1,
            "title": "Interstellar",
            "genre": "Sci-Fi",
            "year": 2014
        },
        {
            "id": 2,
            "title": "Inception",
            "genre": "Action",
            "year": 2010
        }
    ]


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/movies", response_model=MovieResponse)
def create_movie(movie: MovieCreate):
    return {
        "message": "Movie received successfully",
        "movie": movie
    }


@app.get("/movies/{movie_id}")
def get_movie(movie_id: int):

    if movie_id == 1:
        return {
            "id": 1,
            "title": "Interstellar",
            "genre": "Sci-Fi"
        }

    raise HTTPException(
        status_code=404,
        detail="Movie not found"
    )


@app.get("/db-movies", response_model=MovieDBListResponse)
def get_movies_from_db():

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:

            cursor.execute(
                """
                SELECT id, title, genre, year
                FROM movies
                ORDER BY id
                """
            )

            movies = cursor.fetchall()

    return {"movies": movies}


# =====================================
# MOVIE SHOWTIME ENDPOINT
# =====================================

@app.get("/movies/{movie_id}/showtimes")
def get_movie_showtimes(
    movie_id: int,
    show_date: date
):

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:

            cursor.execute(
                """
                SELECT
                    s.id AS showtime_id,
                    t.name AS theatre_name,
                    s.show_date,
                    s.show_time
                FROM showtimes s
                JOIN theatres t ON s.theatre_id = t.id
                WHERE s.movie_id = %s
                AND s.show_date = %s
                ORDER BY s.show_time
                """,
                (movie_id, show_date)
            )

            showtimes = cursor.fetchall()

    return {
        "movie_id": movie_id,
        "showtimes": showtimes
    }


# =====================================
# SEAT AVAILABILITY ENDPOINT
# =====================================

@app.get(
    "/showtimes/{showtime_id}/seats",
    response_model=SeatListResponse
)
def get_showtime_seats(showtime_id: int):

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:

            cursor.execute(
                """
                SELECT seat_number, status
                FROM seat_inventory
                WHERE showtime_id = %s
                ORDER BY seat_number
                """,
                (showtime_id,)
            )

            seats = cursor.fetchall()

    return {
        "showtime_id": showtime_id,
        "seats": seats
    }


# =====================================
# SEAT RESERVATION ENDPOINT
# =====================================

@app.post(
    "/showtimes/{showtime_id}/reserve",
    response_model=SeatReservationResponse
)
def reserve_seat(
    showtime_id: int,
    request: SeatReservationRequest
):

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:

            cursor.execute(
                """
                UPDATE seat_inventory
                SET status = 'reserved'
                WHERE showtime_id = %s
                AND seat_number = %s
                AND status = 'available'
                RETURNING seat_number, status
                """,
                (showtime_id, request.seat_number)
            )

            reserved_seat = cursor.fetchone()

            if reserved_seat is None:
                raise HTTPException(
                    status_code=409,
                    detail="Seat is unavailable or does not exist."
                )

    return {
        "message": "Seat reserved successfully",
        "showtime_id": showtime_id,
        "seat_number": reserved_seat["seat_number"],
        "status": reserved_seat["status"]
    }


# =====================================
# BOOKING CREATION ENDPOINT
# =====================================

@app.post("/bookings", response_model=BookingResponse)
def create_booking(request: BookingCreateRequest):

    if not request.seat_numbers:
        raise HTTPException(
            status_code=400,
            detail="At least one seat must be selected."
        )

    if len(request.seat_numbers) != len(set(request.seat_numbers)):
        raise HTTPException(
            status_code=400,
            detail="Duplicate seats are not allowed."
        )

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:

            # Step 1: Verify and lock reserved seats
            cursor.execute(
                """
                SELECT id, seat_number
                FROM seat_inventory
                WHERE showtime_id = %s
                AND seat_number = ANY(%s)
                AND status = 'reserved'
                ORDER BY seat_number
                FOR UPDATE
                """,
                (request.showtime_id, request.seat_numbers)
            )

            reserved_seats = cursor.fetchall()

            if len(reserved_seats) != len(request.seat_numbers):
                raise HTTPException(
                    status_code=409,
                    detail="One or more seats are unavailable or not reserved."
                )

            # Step 2: Calculate total amount
            total_amount = len(reserved_seats) * 250

            # Step 3: Create booking
            cursor.execute(
                """
                INSERT INTO bookings
                (showtime_id, total_amount, booking_status)
                VALUES (%s, %s, 'pending')
                RETURNING id
                """,
                (request.showtime_id, total_amount)
            )

            booking_id = cursor.fetchone()["id"]

            # Step 4: Associate seats with booking
            for seat in reserved_seats:
                cursor.execute(
                    """
                    INSERT INTO booking_seats
                    (booking_id, seat_inventory_id)
                    VALUES (%s, %s)
                    """,
                    (booking_id, seat["id"])
                )

            # Step 5: Mark seats as booked
            cursor.execute(
                """
                UPDATE seat_inventory
                SET status = 'booked'
                WHERE id = ANY(%s)
                """,
                ([seat["id"] for seat in reserved_seats],)
            )

    return {
        "message": "Booking created successfully",
        "booking_id": booking_id,
        "showtime_id": request.showtime_id,
        "seat_numbers": [
            seat["seat_number"] for seat in reserved_seats
        ],
        "total_amount": float(total_amount),
        "booking_status": "pending"
    }


# =====================================
# MOCK PAYMENT ENDPOINT
# =====================================

@app.post(
    "/bookings/{booking_id}/payment",
    response_model=PaymentResponse
)
def process_mock_payment(
    booking_id: int,
    request: PaymentRequest
):

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:

            # Step 1: Find and lock the booking
            cursor.execute(
                """
                SELECT id, total_amount, booking_status
                FROM bookings
                WHERE id = %s
                FOR UPDATE
                """,
                (booking_id,)
            )

            booking = cursor.fetchone()

            if not booking:
                raise HTTPException(
                    status_code=404,
                    detail="Booking not found."
                )

            # Step 2: Prevent duplicate payment processing
            if booking["booking_status"] != "pending":
                raise HTTPException(
                    status_code=409,
                    detail="This booking has already been processed."
                )

            # Step 3: Create mock payment record
            cursor.execute(
                """
                INSERT INTO payments
                (booking_id, amount, payment_status, payment_method)
                VALUES (%s, %s, %s, 'mock')
                RETURNING id
                """,
                (
                    booking_id,
                    booking["total_amount"],
                    request.outcome
                )
            )

            payment_id = cursor.fetchone()["id"]

            # Step 4: Handle successful payment
            if request.outcome == "success":

                cursor.execute(
                    """
                    UPDATE bookings
                    SET booking_status = 'confirmed'
                    WHERE id = %s
                    """,
                    (booking_id,)
                )

                booking_status = "confirmed"
                message = "Mock payment successful. Booking confirmed."

            # Step 5: Handle failed payment
            else:

                cursor.execute(
                    """
                    UPDATE bookings
                    SET booking_status = 'payment_failed'
                    WHERE id = %s
                    """,
                    (booking_id,)
                )

                # Release the seats
                cursor.execute(
                    """
                    UPDATE seat_inventory
                    SET status = 'available'
                    WHERE id IN (
                        SELECT seat_inventory_id
                        FROM booking_seats
                        WHERE booking_id = %s
                    )
                    AND status = 'booked'
                    """,
                    (booking_id,)
                )

                booking_status = "payment_failed"
                message = "Mock payment failed. Seats released."

    return {
        "message": message,
        "booking_id": booking_id,
        "payment_id": payment_id,
        "payment_status": request.outcome,
        "booking_status": booking_status
    }


# =====================================
# BOOKING CANCELLATION ENDPOINT
# =====================================

@app.post(
    "/bookings/{booking_id}/cancel",
    response_model=CancellationResponse
)
def cancel_booking(booking_id: int):

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:

            # Step 1: Find and lock the booking
            cursor.execute(
                """
                SELECT id, booking_status
                FROM bookings
                WHERE id = %s
                FOR UPDATE
                """,
                (booking_id,)
            )

            booking = cursor.fetchone()

            if not booking:
                raise HTTPException(
                    status_code=404,
                    detail="Booking not found."
                )

            # Step 2: Only pending bookings can be cancelled
            if booking["booking_status"] != "pending":
                raise HTTPException(
                    status_code=409,
                    detail="Only pending bookings can be cancelled."
                )

            # Step 3: Update booking status
            cursor.execute(
                """
                UPDATE bookings
                SET booking_status = 'cancelled'
                WHERE id = %s
                """,
                (booking_id,)
            )

            # Step 4: Release the seats
            cursor.execute(
                """
                UPDATE seat_inventory
                SET status = 'available'
                WHERE id IN (
                    SELECT seat_inventory_id
                    FROM booking_seats
                    WHERE booking_id = %s
                )
                AND status = 'booked'
                """,
                (booking_id,)
            )

    return {
        "message": "Booking cancelled successfully. Seats released.",
        "booking_id": booking_id,
        "booking_status": "cancelled"
    }
