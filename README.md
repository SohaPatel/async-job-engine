# Async Job Engine

An asynchronous job processing system built with Python AsyncIO, FastAPI, SQLAlchemy, and SQLite.

## Features

* Async producer-consumer architecture
* Concurrent worker pool
* SQLite persistence
* Job status tracking
* Retry mechanism
* Dead Letter Queue (DLQ)
* Crash recovery
* Worker heartbeats
* Metrics monitoring
* FastAPI REST APIs
* Swagger documentation

## Architecture

Producer → Queue → Workers → Processor → Database

Failed jobs:
Retry → Retry → Retry → Dead Letter Queue

## Tech Stack

* Python 3.11
* AsyncIO
* FastAPI
* SQLAlchemy
* SQLite
* Pydantic

## API Endpoints

GET /health

GET /jobs

GET /jobs/{job_id}

GET /metrics

GET /workers

GET /dead-letter-jobs

## Running Locally

```bash
python -m venv venv
source venv/bin/activate

pip install -r requirements.txt

python -m app.main
```

Run API:

```bash
uvicorn app.api.main:app --reload
```

Swagger UI:

http://127.0.0.1:8000/docs

## Concepts Demonstrated

* AsyncIO
* Coroutines
* Event Loop
* Concurrency
* Producer-Consumer Pattern
* Retry Handling
* Dead Letter Queue
* Monitoring
* Persistence
* FastAPI


