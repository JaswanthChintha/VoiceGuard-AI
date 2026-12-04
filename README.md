# VoiceGuard AI

**AI Voice Agent Safety and Invariant Verification**

VoiceGuard AI is a voice-agent conversation monitoring system that analyzes conversation transcripts, detects potential safety violations, and stores analysis results for review.

## Features

- **Conversation Analysis:** Analyze transcripts and identify potential safety violations.
- **Safety Categories:** Detect abusive language, misleading statements, privacy violations, and unauthorized promises.
- **Severity Classification:** Classify detected violations as CRITICAL, HIGH, or MEDIUM.
- **Privacy Protection:** Mask sensitive information in stored transcripts and support database cleanup and auditing.
- **Conversation History:** Search, filter, sort, and view previously analyzed conversations.
- **Dashboard:** View conversation statistics, violation categories, and severity breakdowns.
- **Batch Analysis:** Submit multiple conversations for analysis.
- **CSV Export:** Export filtered conversation records.
- **Automated Testing:** Validate API behavior, detection rules, database operations, and concurrent requests.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| API Server | Uvicorn |
| Database | SQLite |
| Frontend | React, Vite |
| Testing | Pytest, HTTPX |
| Container Configuration | Docker, Docker Compose |

## Project Structure

```text
VoiceGuard-AI/
├── data/
├── frontend/
├── src/
│   ├── api/
│   ├── database/
│   ├── safety_engine/
│   ├── run_evaluation.py
│   ├── benchmark.py
│   └── check_database.py
├── tests/
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── run.bat
└── README.md
```

## Prerequisites

- Python 3.10 or later
- Node.js and npm
- Git

## Installation

Clone the repository:

```cmd
git clone https://github.com/JaswanthChintha/VoiceGuard-AI.git
cd VoiceGuard-AI
```

Create and activate a Python virtual environment:

```cmd
python -m venv .venv
.venv\Scripts\activate
```

Install backend dependencies:

```cmd
python -m pip install -r requirements.txt
```

Install frontend dependencies:

```cmd
cd frontend
npm install
cd ..
```

## Run the Application

After completing installation, run the following command from the project root:

```cmd
run.bat
```

This starts the backend and frontend in separate terminal windows.

**Application URLs:**

- Frontend: http://localhost:5173
- Backend: http://127.0.0.1:8000
- API documentation: http://127.0.0.1:8000/docs

Keep both server windows running while using the application.

### Run the Backend Separately

If you want to start only the backend:

```cmd
.venv\Scripts\activate
python -m uvicorn src.api.main:app --host 127.0.0.1 --port 8000
```

### Run the Frontend Separately

Open another CMD terminal:

```cmd
cd frontend
npm run dev
```

Open http://localhost:5173 in your browser.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Backend health/root endpoint |
| POST | `/analyze` | Analyze one conversation |
| POST | `/analyze/batch` | Analyze multiple conversations |
| GET | `/conversations` | Retrieve conversation history |
| GET | `/conversations/{conversation_id}` | Retrieve conversation details |
| GET | `/stats` | Retrieve dashboard statistics |

Interactive API documentation is available at `/docs`.

## Run Automated Tests

From the project root, with the virtual environment activated:

```cmd
python -m pytest -q
```

The automated test suite contains 57 passing tests covering detector, API, database, privacy, and concurrency behaviour.

## Run Sample Evaluation

Start the backend first. Then, from another CMD terminal in the project root, activate the virtual environment and run:

```cmd
.venv\Scripts\activate
python -m src.run_evaluation
```

The evaluation runner processes the sample conversations in `data/sample_conversations.json` and reports safe conversations, flagged conversations, detected violations, processing time, and throughput.

## Detection Approach

The current safety engine uses deterministic, rule-based pattern matching to identify potential violations in conversation transcripts.

It is a baseline invariant-verification system. It does not claim to provide semantic understanding of every possible conversation or replace human review.

## Benchmark Results

Recorded local benchmark results:

| Requests | Workers | Successful | Throughput |
|---:|---:|---:|---:|
| 100 | 10 | 100 | 82.04 req/s |
| 1,000 | 20 | 1,000 | 128.60 req/s |
| 5,000 | 50 | 5,000 | 141.61 req/s |

These are local measurements, not production capacity guarantees. Performance can vary depending on hardware and environment.

## Docker

The repository includes a Dockerfile and Docker Compose configuration. **The Docker setup has not been tested in the development environment**, so container execution is not currently verified.

Where Docker is available, the intended command is:

```cmd
docker compose up --build
```

The backend is configured to use port `8000`.

## Project Status

VoiceGuard AI includes a working backend, React dashboard, conversation analysis, database persistence, automated tests, sample evaluation, and local benchmark scripts.

The project is being developed for the **Yubi Engineering Campus Challenge – Problem 4: AI Voice Agent Safety & Invariant Verification**.