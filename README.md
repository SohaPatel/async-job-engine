# Async Job Engine

An asynchronous job processing engine built using **Python, AsyncIO, FastAPI, SQLAlchemy, and SQLite**. It implements a concurrent producer-consumer architecture with multiple workers, persistent job storage, automatic retries, a Dead Letter Queue (DLQ), crash recovery, and real-time monitoring.

The project demonstrates how an asynchronous job processing system can manage, execute, monitor, and recover background tasks efficiently.

## Features

- **Asynchronous Processing:** Uses Python AsyncIO for non-blocking job execution.
- **Producer-Consumer Architecture:** Separates job creation from job execution.
- **Concurrent Worker Pool:** Multiple workers process jobs concurrently.
- **Job Queue:** Manages pending jobs for worker execution.
- **Database Persistence:** Stores job information using SQLite and SQLAlchemy.
- **Job Status Tracking:** Tracks job execution states.
- **Automatic Retry Mechanism:** Retries failed jobs.
- **Dead Letter Queue (DLQ):** Stores jobs that exceed the retry limit.
- **Crash Recovery:** Recovers eligible jobs from persistent storage when the engine restarts.
- **Worker Heartbeats:** Tracks worker activity.
- **Metrics Monitoring:** Monitors completed, failed, active, and retried jobs.
- **REST API:** Provides endpoints to inspect jobs, workers, and system metrics.
- **API Documentation:** Interactive Swagger documentation through FastAPI.

## Architecture

The system follows an asynchronous producer-consumer architecture.

```text
             Job Producer
                  |
                  v
              Job Queue
                  |
          -----------------
          |       |       |
       Worker  Worker  Worker
          |       |       |
          -----------------
                  |
                  v
             Job Processor
                  |
          -----------------
          |               |
       Success          Failure
          |               |
          v               v
       Database        Retry Logic
                          |
                    Retry Limit
                          |
                          v
                  Dead Letter Queue
```

### Job Processing Workflow

1. The producer generates jobs and adds them to the queue.
2. Workers asynchronously retrieve jobs from the queue.
3. The processor executes each job.
4. Successful jobs are recorded in the database.
5. Failed jobs are retried according to the retry mechanism.
6. Jobs exceeding the retry limit are moved to the Dead Letter Queue.
7. The monitoring system tracks job metrics and worker heartbeats.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core programming language |
| AsyncIO | Asynchronous programming and concurrency |
| FastAPI | REST API development |
| SQLAlchemy | Database ORM and asynchronous database access |
| SQLite | Persistent job storage |
| aiosqlite | Asynchronous SQLite driver |
| Pydantic | Data validation and models |
| Uvicorn | ASGI server |

## Project Structure

```text
async-job-engine/
│
├── app/
│   ├── api/             # REST API routes and server
│   ├── config/          # Application settings
│   ├── core/            # Logging, metrics, worker registry and shutdown
│   ├── db/              # Database configuration and repository
│   ├── exceptions/      # Custom job exceptions
│   ├── models/          # Job and response models
│   ├── processors/      # Job processing logic
│   ├── producers/       # Job producer
│   ├── queue/           # Job queue and Dead Letter Queue
│   ├── workers/         # Worker implementation
│   └── main.py          # Main job engine entry point
│
├── tests/               # Test directory
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.12 or later
- pip
- Git

### 1. Clone the repository

```bash
git clone https://github.com/SohaPatel/async-job-engine.git
cd async-job-engine
```

### 2. Create a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the Application

The project has two entry points.

### 1. Start the Async Job Engine

```bash
python -m app.main
```

This starts the asynchronous job processing system, including the producer, worker pool, job queue, and monitoring system.

### 2. Start the REST API

Open a separate terminal, activate the virtual environment, and run:

```bash
uvicorn app.api.server:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### 3. Swagger API Documentation

Open the following URL in your browser:

http://127.0.0.1:8000/docs

## API Endpoints

The project exposes REST endpoints for monitoring and inspecting the job processing system.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | Health check |
| GET | `/jobs` | Retrieve jobs |
| GET | `/jobs/{job_id}` | Retrieve a specific job |
| GET | `/metrics` | View job processing metrics |
| GET | `/workers` | View worker information |
| GET | `/dead-letter-jobs` | Retrieve failed jobs in the DLQ |

## Concepts Demonstrated

- Asynchronous Programming
- Python Coroutines and Event Loop
- Concurrent Task Execution
- Producer-Consumer Design Pattern
- Background Job Processing
- Database Persistence
- Retry Mechanisms
- Dead Letter Queue
- Crash Recovery
- Worker Monitoring and Heartbeats
- REST API Development

## Author

**Soha Patel**

GitHub: https://github.com/SohaPatel
