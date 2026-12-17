# Document Intelligence API

A FastAPI backend service for structured document data extraction powered by the Gemini API and anomaly detection using Scikit-learn (`IsolationForest`).

## Tech Stack

- **Framework:** FastAPI + Uvicorn
- **AI / Extraction:** Google Gemini API
- **Anomaly Detection:** Scikit-learn (`IsolationForest`)
- **Database & Validation:** SQLite / SQLAlchemy + Pydantic
- **Testing:** `pytest`

## Project Structure

- `app/` — FastAPI application, routes, schemas, database setup, document extraction (`extractor.py`), and anomaly detection (`anomaly.py`)
- `tests/` — Automated test suite
- `.env.example` — Template for required environment variables
- `run.bat` — Windows startup script for running the service
- `requirements.txt` — Python dependencies

## Setup & Installation

1. Create and activate a virtual environment in PowerShell:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1