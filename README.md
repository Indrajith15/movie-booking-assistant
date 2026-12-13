# Movie Booking Assistant 🎬

A full-stack movie booking application built using **React, FastAPI, Python and PostgreSQL**, with practical exploration of LLM tool calling, MCP and LangGraph.

## Features

- Browse, search and filter movies.
- View showtimes and seat availability.
- Select and reserve seats.
- Create bookings with PostgreSQL persistence.
- Simulated successful and failed payments.
- Cancel pending bookings and release seats.
- Track booking and payment statuses.

## Tech Stack

- **Frontend:** React 19, JavaScript, Vite
- **Backend:** Python, FastAPI
- **Database:** PostgreSQL, Psycopg
- **AI:** Ollama, Qwen, LangGraph
- **Tool Integration:** MCP, Python tool calling

## Architecture

```mermaid
flowchart TD
    A[React Frontend] --> B[FastAPI Backend]
    B --> C[PostgreSQL Database]
    D[LLM Agent Modules] --> E[Python Tools]
    E --> F[MCP]
    D --> G[LangGraph Workflows]
```

The React application communicates with FastAPI through REST APIs. PostgreSQL manages movie, showtime, seat, booking and payment data. Separate AI modules explore agent workflows and tool integration.

## Run Locally

### Prerequisites
- Python
- Node.js and npm
- PostgreSQL
- Ollama (for local LLM modules)

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd movie-booking-assistant
```

### 2. Install backend dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=movie_booking_db
DB_USER=your_username
DB_PASSWORD=your_password
```

Configure PostgreSQL and initialize the required database tables and sample data.

### 4. Start the backend

```powershell
cd backend
uvicorn main:app --reload
```

### 5. Start the frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

- Frontend: http://localhost:5173
- Backend: http://127.0.0.1:8000
- API documentation: http://127.0.0.1:8000/docs

## Testing

Verified workflows:
- Movie and showtime retrieval.
- Seat reservation and booking creation.
- Successful and failed simulated payments.
- Booking cancellation and seat release.
- React and FastAPI integration.

## Limitations

- Payments are simulated; no real payment gateway.
- Uses sample movie and showtime data.
- Authentication and user accounts are not implemented.
- Customer details are not persisted.
- Docker deployment is not implemented.

## Project Goal

Demonstrate practical full-stack development, REST API integration, database management, booking workflows and foundational GenAI engineering concepts.