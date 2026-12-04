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
| Container Setup | Docker, Docker Compose |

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

## Run the Backend

On Windows, run:

```powershell
run.bat
```

Alternatively:

```powershell
.venv\Scripts\activate
python -m uvicorn src.api.main:app --reload
```

The backend runs at:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

## Run the Frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the frontend URL displayed by Vite, normally:

```text
http://localhost:5173
```

Keep both backend and frontend servers running while using the application.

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

From the project root:

```powershell
.venv\Scripts\python.exe -m pytest -q
```

Latest recorded test result:

- 56 tests passed
- 0 failures
- 1 non-fatal deprecation warning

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

The repository includes a Dockerfile and Docker Compose configuration.

Where Docker is available:

```bash
docker compose up --build
```

The backend is exposed on port `8000`.

## Project Status

VoiceGuard AI includes a working backend, React dashboard, conversation analysis, database persistence, automated tests, and local benchmark scripts.

The project is being developed for the **Yubi Engineering Campus Challenge – Problem 4: AI Voice Agent Safety & Invariant Verification**.