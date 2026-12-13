
import './App.css'
import { useState, useEffect } from 'react'

import MovieCard from './components/MovieCard'

import interstellar from './assets/interstellar.jpg'
import inception from './assets/inception.jpg'
import avatar from './assets/avatar.jpg'
import darkKnight from './assets/dark-knight.jpg'

const API_URL = "http://127.0.0.1:8000"

function App() {

  // Movie selection and filters
  const [selectedMovie, setSelectedMovie] = useState(null)
  const [searchTerm, setSearchTerm] = useState("")
  const [selectedGenre, setSelectedGenre] = useState("All")

  // Database movies
  const [movies, setMovies] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  // Booking details
  const [selectedDate, setSelectedDate] = useState("")
  const [selectedShowtime, setSelectedShowtime] = useState(null)

  const [customerName, setCustomerName] = useState("")
  const [customerEmail, setCustomerEmail] = useState("")

  // Showtime data
  const [showtimes, setShowtimes] = useState([])
  const [showtimeLoading, setShowtimeLoading] = useState(false)
  const [showtimeError, setShowtimeError] = useState("")

  // Seat availability data
  const [seats, setSeats] = useState([])
  const [seatLoading, setSeatLoading] = useState(false)
  const [seatError, setSeatError] = useState("")
  const [selectedSeats, setSelectedSeats] = useState([])

  // Booking and payment state
  const [bookingLoading, setBookingLoading] = useState(false)
  const [bookingError, setBookingError] = useState("")
  const [booking, setBooking] = useState(null)

  const [paymentLoading, setPaymentLoading] = useState(false)
  const [paymentError, setPaymentError] = useState("")
  const [paymentResult, setPaymentResult] = useState(null)

  // Cancellation state
  const [cancellationLoading, setCancellationLoading] = useState(false)
  const [cancellationError, setCancellationError] = useState("")
  const [cancellationResult, setCancellationResult] = useState(null)

  // Additional movie presentation details
  const moviePresentation = {
    Interstellar: {
      rating: 8.7,
      language: "English",
      poster: interstellar,
      description:
        "A team of explorers travel through a wormhole in space in an attempt to ensure humanity's survival."
    },

    Inception: {
      rating: 8.8,
      language: "English",
      poster: inception,
      description:
        "A thief who steals corporate secrets through dream-sharing technology is given the inverse task of planting an idea into the mind of a C.E.O."
    },

    Avatar: {
      rating: 7.9,
      language: "English",
      poster: avatar,
      description:
        "A paraplegic Marine dispatched to Pandora becomes torn between following his orders and protecting its world."
    },

    "The Dark Knight": {
      rating: 9.0,
      language: "English",
      poster: darkKnight,
      description:
        "When the Joker wreaks havoc in Gotham, Batman must confront one of his greatest challenges."
    }
  }

  // Fetch movies from PostgreSQL through FastAPI
  useEffect(() => {

    fetch(`${API_URL}/db-movies`)
      .then(response => {
        if (!response.ok) {
          throw new Error("Failed to fetch movies")
        }

        return response.json()
      })
      .then(data => {

        const databaseMovies = data.movies.map(movie => ({
          ...movie,
          ...(moviePresentation[movie.title] || {})
        }))

        setMovies(databaseMovies)
      })
      .catch(error => {
        console.error("Error fetching movies:", error)
        setError("Unable to load movies. Please try again.")
      })
      .finally(() => {
        setLoading(false)
      })

  }, [])

  // Fetch showtimes when movie and date are selected
  useEffect(() => {

    if (!selectedMovie || !selectedDate) {
      setShowtimes([])
      setSelectedShowtime(null)
      return
    }

    const controller = new AbortController()

    async function fetchShowtimes() {

      setShowtimeLoading(true)
      setShowtimeError("")
      setShowtimes([])
      setSelectedShowtime(null)

      try {

        const params = new URLSearchParams({
          show_date: selectedDate
        })

        const response = await fetch(
          `${API_URL}/movies/${selectedMovie.id}/showtimes?${params}`,
          { signal: controller.signal }
        )

        if (!response.ok) {
          throw new Error("Failed to fetch showtimes")
        }

        const data = await response.json()

        setShowtimes(data.showtimes)

      } catch (error) {

        if (error.name !== "AbortError") {
          console.error("Error fetching showtimes:", error)
          setShowtimeError("Unable to load showtimes. Please try again.")
        }

      } finally {

        if (!controller.signal.aborted) {
          setShowtimeLoading(false)
        }

      }
    }

    fetchShowtimes()

    return () => controller.abort()

  }, [selectedMovie, selectedDate])

  // Fetch seats for the selected showtime
  const fetchSeats = async (showtimeId) => {

    const response = await fetch(
      `${API_URL}/showtimes/${showtimeId}/seats`
    )

    if (!response.ok) {
      throw new Error("Unable to refresh seat availability.")
    }

    const data = await response.json()

    setSeats(data.seats)

  }

  useEffect(() => {

    if (!selectedShowtime) {
      setSeats([])
      setSelectedSeats([])
      return
    }

    const controller = new AbortController()

    async function loadSeats() {

      setSeatLoading(true)
      setSeatError("")
      setSeats([])
      setSelectedSeats([])

      try {

        const response = await fetch(
          `${API_URL}/showtimes/${selectedShowtime.showtime_id}/seats`,
          { signal: controller.signal }
        )

        if (!response.ok) {
          throw new Error("Failed to fetch seats")
        }

        const data = await response.json()

        setSeats(data.seats)

      } catch (error) {

        if (error.name !== "AbortError") {
          console.error("Error fetching seats:", error)
          setSeatError("Unable to load seats. Please try again.")
        }

      } finally {

        if (!controller.signal.aborted) {
          setSeatLoading(false)
        }

      }
    }

    loadSeats()

    return () => controller.abort()

  }, [selectedShowtime])

  // Search and genre filtering
  const filteredMovies = movies.filter(movie => {

    const matchesSearch = movie.title
      .toLowerCase()
      .includes(searchTerm.toLowerCase())

    const matchesGenre =
      selectedGenre === "All" || movie.genre === selectedGenre

    return matchesSearch && matchesGenre

  })

  // Select or deselect a seat
  const handleSeatSelection = (seat) => {

    if (seat.status !== "available" || booking) {
      return
    }

    setSelectedSeats(previousSeats => {

      if (previousSeats.includes(seat.seat_number)) {
        return previousSeats.filter(
          seatNumber => seatNumber !== seat.seat_number
        )
      }

      return [...previousSeats, seat.seat_number]

    })

  }

  // Reserve seats and create a booking
  const handleBooking = async (event) => {

    event.preventDefault()

    if (!selectedSeats.length) {
      setBookingError("Please select at least one seat.")
      return
    }

    setBookingLoading(true)
    setBookingError("")
    setBooking(null)
    setPaymentResult(null)
    setCancellationResult(null)

    try {

      // Step 1: Reserve each selected seat
      for (const seatNumber of selectedSeats) {

        const reserveResponse = await fetch(
          `${API_URL}/showtimes/${selectedShowtime.showtime_id}/reserve`,
          {
            method: "POST",
            headers: {
              "Content-Type": "application/json"
            },
            body: JSON.stringify({
              seat_number: seatNumber
            })
          }
        )

        const reserveData = await reserveResponse.json()

        if (!reserveResponse.ok) {
          throw new Error(
            reserveData.detail || `Unable to reserve seat ${seatNumber}.`
          )
        }

      }

      // Step 2: Create booking
      const bookingResponse = await fetch(
        `${API_URL}/bookings`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            showtime_id: selectedShowtime.showtime_id,
            seat_numbers: selectedSeats
          })
        }
      )

      const bookingData = await bookingResponse.json()

      if (!bookingResponse.ok) {
        throw new Error(
          bookingData.detail || "Unable to create booking."
        )
      }

      // Step 3: Save booking response
      setBooking(bookingData)

      // Refresh seats
      await fetchSeats(selectedShowtime.showtime_id)

    } catch (error) {

      console.error("Booking error:", error)

      setBookingError(error.message)

      try {
        await fetchSeats(selectedShowtime.showtime_id)
      } catch (refreshError) {
        console.error("Seat refresh error:", refreshError)
      }

    } finally {

      setBookingLoading(false)

    }

  }

  // Process simulated payment
  const handlePayment = async (outcome) => {

    if (!booking) {
      return
    }

    setPaymentLoading(true)
    setPaymentError("")

    try {

      const response = await fetch(
        `${API_URL}/bookings/${booking.booking_id}/payment`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            outcome: outcome
          })
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.detail || "Payment processing failed."
        )
      }

      setPaymentResult(data)

      setBooking(previousBooking => ({
        ...previousBooking,
        booking_status: data.booking_status
      }))

      await fetchSeats(selectedShowtime.showtime_id)

    } catch (error) {

      console.error("Payment error:", error)
      setPaymentError(error.message)

      try {
        await fetchSeats(selectedShowtime.showtime_id)
      } catch (refreshError) {
        console.error("Seat refresh error:", refreshError)
      }

    } finally {

      setPaymentLoading(false)

    }

  }

  // Cancel a pending booking
  const handleCancellation = async () => {

    if (!booking || booking.booking_status !== "pending") {
      return
    }

    const confirmed = window.confirm(
      "Are you sure you want to cancel this booking?"
    )

    if (!confirmed) {
      return
    }

    setCancellationLoading(true)
    setCancellationError("")

    try {

      const response = await fetch(
        `${API_URL}/bookings/${booking.booking_id}/cancel`,
        {
          method: "POST"
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to cancel booking."
        )
      }

      setCancellationResult(data)

      setBooking(previousBooking => ({
        ...previousBooking,
        booking_status: data.booking_status
      }))

      await fetchSeats(selectedShowtime.showtime_id)

    } catch (error) {

      console.error("Cancellation error:", error)
      setCancellationError(error.message)

      try {
        await fetchSeats(selectedShowtime.showtime_id)
      } catch (refreshError) {
        console.error("Seat refresh error:", refreshError)
      }

    } finally {

      setCancellationLoading(false)

    }

  }

  return (

    <div>

      <h1>Movie Booking Assistant</h1>

      {/* Movie search */}
      <input
        type="text"
        placeholder="Search for a movie..."
        value={searchTerm}
        onChange={(event) => setSearchTerm(event.target.value)}
      />

      {/* Genre filter */}
      <select
        value={selectedGenre}
        onChange={(event) => setSelectedGenre(event.target.value)}
      >
        <option value="All">All Genres</option>
        <option value="Action">Action</option>
        <option value="Sci-Fi">Sci-Fi</option>
        <option value="Adventure">Adventure</option>
      </select>

      {/* Date selection */}
      <input
        type="date"
        min="2026-12-10"
        value={selectedDate}
        onChange={(event) => {
          setSelectedDate(event.target.value)
          setSelectedShowtime(null)
          setBooking(null)
          setPaymentResult(null)
          setCancellationResult(null)
          setSelectedSeats([])
        }}
      />

      {/* Movie cards */}
      <div className="movie-list">

        {loading ? (

          <p>Loading movies...</p>

        ) : error ? (

          <p>{error}</p>

        ) : filteredMovies.length > 0 ? (

          filteredMovies.map(movie => (

            <MovieCard
              key={movie.id}
              title={movie.title}
              genre={movie.genre}
              rating={movie.rating}
              year={movie.year}
              language={movie.language}
              poster={movie.poster}
              description={movie.description}
              onSelect={() => {
                setSelectedMovie(movie)
                setSelectedShowtime(null)
                setBooking(null)
                setPaymentResult(null)
                setCancellationResult(null)
                setSelectedSeats([])
              }}
            />

          ))

        ) : (

          <p>No movies found.</p>

        )}

      </div>

      {/* Selected movie */}
      {selectedMovie && (
        <h2>You selected: {selectedMovie.title}</h2>
      )}

      {/* Selected date */}
      {selectedDate && (
        <p>Selected Date: {selectedDate}</p>
      )}

      {/* Showtime selection */}
      {selectedMovie && selectedDate && (

        <div>

          <h3>Available Showtimes</h3>

          {showtimeLoading ? (

            <p>Loading showtimes...</p>

          ) : showtimeError ? (

            <p>{showtimeError}</p>

          ) : showtimes.length > 0 ? (

            showtimes.map(showtime => (

              <button
                type="button"
                key={showtime.showtime_id}
                onClick={() => {
                  setSelectedShowtime(showtime)
                  setBooking(null)
                  setPaymentResult(null)
                  setCancellationResult(null)
                  setBookingError("")
                  setPaymentError("")
                  setCancellationError("")
                }}
                style={{
                  backgroundColor:
                    selectedShowtime?.showtime_id === showtime.showtime_id
                      ? "lightgreen"
                      : "#333",
                  color:
                    selectedShowtime?.showtime_id === showtime.showtime_id
                      ? "black"
                      : "white",
                  margin: "5px",
                  padding: "10px",
                  border: "1px solid #777",
                  borderRadius: "5px",
                  cursor: "pointer"
                }}
              >
                {showtime.theatre_name} - {showtime.show_time}

              </button>

            ))

          ) : (

            <p>No showtimes available for this date.</p>

          )}

        </div>

      )}

      {/* Selected showtime */}
      {selectedShowtime && (

        <div>
          <p>Selected Theatre: {selectedShowtime.theatre_name}</p>
          <p>Selected Showtime: {selectedShowtime.show_time}</p>
        </div>

      )}

      {/* Seat selection */}
      {selectedShowtime && (

        <div className="seat-selection">

          <h2>Select Your Seats</h2>

          <p>Choose your preferred available seats.</p>

          {seatLoading ? (

            <p>Loading seats...</p>

          ) : seatError ? (

            <p>{seatError}</p>

          ) : seats.length > 0 ? (

            <>

              <div
                style={{
                  backgroundColor: "#ddd",
                  color: "#222",
                  padding: "10px",
                  margin: "20px auto",
                  maxWidth: "350px",
                  borderRadius: "5px",
                  textAlign: "center",
                  fontWeight: "bold"
                }}
              >
                SCREEN
              </div>

              <div
                style={{
                  display: "flex",
                  justifyContent: "center",
                  flexWrap: "wrap",
                  gap: "12px",
                  maxWidth: "350px",
                  margin: "20px auto"
                }}
              >

                {seats.map(seat => {

                  const isSelected = selectedSeats.includes(
                    seat.seat_number
                  )

                  const isAvailable = seat.status === "available"

                  let backgroundColor = "#8b3a3a"

                  if (isSelected) {
                    backgroundColor = "#287a48"
                  } else if (isAvailable) {
                    backgroundColor = "#444"
                  }

                  return (

                    <button
                      type="button"
                      key={seat.seat_number}
                      disabled={!isAvailable || booking !== null}
                      onClick={() => handleSeatSelection(seat)}
                      style={{
                        width: "55px",
                        height: "45px",
                        backgroundColor,
                        color: "white",
                        border: "1px solid #888",
                        borderRadius: "6px",
                        cursor:
                          isAvailable && !booking
                            ? "pointer"
                            : "not-allowed",
                        opacity: isAvailable ? 1 : 0.65
                      }}
                    >
                      {seat.seat_number}

                    </button>

                  )

                })}

              </div>

              <div
                style={{
                  display: "flex",
                  justifyContent: "center",
                  flexWrap: "wrap",
                  gap: "15px",
                  margin: "20px"
                }}
              >
                <span>⬛ Available</span>
                <span>🟩 Selected</span>
                <span>🟥 Unavailable</span>
              </div>

              <div>

                <h3>Selected Seats</h3>

                {selectedSeats.length > 0 ? (

                  <p>{selectedSeats.join(", ")}</p>

                ) : (

                  <p>No seats selected yet.</p>

                )}

                <p>Total Tickets: {selectedSeats.length}</p>
                <p>Total Amount: ₹{selectedSeats.length * 250}</p>

              </div>

            </>

          ) : (

            <p>No seats found for this showtime.</p>

          )}

        </div>

      )}

      {/* Booking form */}
      {selectedMovie &&
        selectedDate &&
        selectedShowtime &&
        selectedSeats.length > 0 &&
        !booking &&
        !seatLoading &&
        !seatError && (

          <div>

            <h2>Complete Your Booking</h2>

            <form onSubmit={handleBooking}>

              <div>
                <label>Full Name</label>
                <br />

                <input
                  type="text"
                  placeholder="Enter your name"
                  value={customerName}
                  onChange={(event) => setCustomerName(event.target.value)}
                  required
                />
              </div>

              <br />

              <div>
                <label>Email Address</label>
                <br />

                <input
                  type="email"
                  placeholder="Enter your email"
                  value={customerEmail}
                  onChange={(event) => setCustomerEmail(event.target.value)}
                  required
                />
              </div>

              <br />

              <button
                type="submit"
                disabled={bookingLoading}
              >
                {bookingLoading ? "Processing Booking..." : "Reserve Seats & Create Booking"}
              </button>

            </form>

            {bookingError && (
              <p style={{ color: "red" }}>{bookingError}</p>
            )}

          </div>

        )}

      {/* Booking summary and payment/cancellation */}
      {booking && (

        <div
          style={{
            border: "1px solid #888",
            borderRadius: "8px",
            padding: "20px",
            marginTop: "25px"
          }}
        >

          <h2>Booking Summary</h2>

          <p>Booking ID: {booking.booking_id}</p>
          <p>Movie: {selectedMovie.title}</p>
          <p>Theatre: {selectedShowtime.theatre_name}</p>
          <p>Date: {selectedDate}</p>
          <p>Showtime: {selectedShowtime.show_time}</p>
          <p>Seats: {booking.seat_numbers.join(", ")}</p>
          <p>Total Amount: ₹{booking.total_amount}</p>
          <p>Booking Status: {booking.booking_status}</p>

          {/* Demo checkout and booking cancellation */}
          {booking.booking_status === "pending" && !paymentResult && !cancellationResult && (

            <>

              <h3>Complete Your Payment</h3>

              <p style={{ color: "#aaa", fontSize: "14px" }}>
                Demo checkout — no real payment will be processed.
              </p>

              <button
                type="button"
                disabled={paymentLoading || cancellationLoading}
                onClick={() => handlePayment("success")}
                style={{
                  backgroundColor: "#16803d",
                  color: "white",
                  padding: "10px 18px",
                  margin: "5px",
                  border: "none",
                  borderRadius: "5px",
                  cursor: paymentLoading || cancellationLoading ? "not-allowed" : "pointer"
                }}
              >
                {paymentLoading ? "Processing Payment..." : `Pay ₹${booking.total_amount}`}
              </button>

              {/* Cancellation button */}
              <button
                type="button"
                disabled={paymentLoading || cancellationLoading}
                onClick={handleCancellation}
                style={{
                  backgroundColor: "#555",
                  color: "white",
                  padding: "10px",
                  margin: "5px",
                  border: "none",
                  borderRadius: "5px",
                  cursor: paymentLoading || cancellationLoading ? "not-allowed" : "pointer"
                }}
              >
                {cancellationLoading ? "Cancelling..." : "Cancel Booking"}
              </button>

            </>

          )}

          {/* Payment errors */}
          {paymentError && (
            <p style={{ color: "red" }}>{paymentError}</p>
          )}

          {/* Cancellation errors */}
          {cancellationError && (
            <p style={{ color: "red" }}>{cancellationError}</p>
          )}

          {/* Payment result */}
          {paymentResult && (

            <div>

              <h3>
                {paymentResult.booking_status === "confirmed"
                  ? "Booking Confirmed!"
                  : "Payment Failed"}
              </h3>

              <p>{paymentResult.message}</p>
              <p>Payment ID: {paymentResult.payment_id}</p>
              <p>Payment Status: {paymentResult.payment_status}</p>
              <p>Booking Status: {paymentResult.booking_status}</p>

            </div>

          )}

          {/* Cancellation result */}
          {cancellationResult && (

            <div>

              <h3>Booking Cancelled</h3>

              <p>{cancellationResult.message}</p>
              <p>Booking ID: {cancellationResult.booking_id}</p>
              <p>Booking Status: {cancellationResult.booking_status}</p>

            </div>

          )}

        </div>

      )}

    </div>

  )

}

export default App
