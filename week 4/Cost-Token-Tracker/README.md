# LLM Cost Monitoring & Token Usage Tracking Service

A lightweight observability and cost-control backend for LLM applications built with **FastAPI**, **SQLite**, and **Google Gemini (`google-genai`)**. It intercepts every LLM request, extracts exact input/output token counts from API metadata, calculates real-time USD and INR costs, enforces spending limits, and exposes a live `/metrics` analytics dashboard.

## Features
- **Exact Token Tracking:** Captures `prompt_token_count`, `candidates_token_count`, and `total_token_count` directly from Gemini's `usage_metadata`.
- **Real-Time Multi-Currency Costing:** Computes exact request costs in **USD** and **INR** based on model-specific input/output token pricing tiers.
- **Persistent SQLite Audit Logs:** Stores every transaction with UTC timestamps, `user_id`, model name, token counts, cost, and latency (`ms`) in `usage_logs.db`.
- **Automated Budget Guardrails:** Blocks incoming requests with HTTP `429` once cumulative spend reaches the configured `DAILY_BUDGET_USD` cap.
- **Analytics Dashboard Endpoint (`GET /metrics`):** Aggregates total requests, token consumption, cumulative spend, average latency, remaining budget, and the 10 most recent API transactions.

## Tech Stack
- **Web Framework:** FastAPI & Uvicorn
- **Database:** SQLite3
- **LLM SDK:** Google GenAI (`gemini-2.5-flash`)
- **Configuration:** Python-dotenv

## Project Structure
```text
Cost-Token-Tracker/
├── .env                # Environment variables (GEMINI_API_KEY)
├── .gitignore          # Excludes .env, venv/, and local SQLite DB
├── database.py         # SQLite schema, pricing engine, and metric queries
├── main.py             # FastAPI web service (/chat & /metrics endpoints)
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
```

## Setup & Execution

### 1. Create Virtual Environment & Install Dependencies
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file in the project root:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Start the FastAPI Server
```bash
uvicorn main:app --reload
```
- **Interactive Swagger UI:** `http://127.0.0`

## API Endpoints & Example Usage

### `POST /chat` — Generate Response with Usage Receipt
**Request:**
```json
{
  "prompt": "Explain LLM token pricing in 2 sentences.",
  "user_id": "user_01",
  "model": "gemini-2.5-flash"
}
```

**Response:**
```json
{
  "response": "LLM token pricing charges users based on the volume of text processed...",
  "usage_receipt": {
    "user_id": "user_01",
    "model": "gemini-2.5-flash",
    "prompt_tokens": 11,
    "output_tokens": 71,
    "total_tokens": 82,
    "cost_usd": 0.00004425,
    "cost_inr": 0.003739,
    "latency_ms": 787.1
  }
}
```

### `GET /metrics` — Cumulative Usage & Budget Dashboard
Returns total requests, prompt/output tokens, cumulative USD/INR spend, average latency, remaining budget, and recent request logs.
