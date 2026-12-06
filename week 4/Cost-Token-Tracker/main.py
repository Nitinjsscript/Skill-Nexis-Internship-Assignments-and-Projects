import os
import time
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from google import genai
from database import init_db, log_usage, get_summary_metrics

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("GEMINI_API_KEY is missing from your .env file")

client = genai.Client(api_key=api_key)
DAILY_BUDGET_USD = 1.00  # Example spending guardrail ($1.00)

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="LLM Cost & Token Usage Tracker API", lifespan=lifespan)

class PromptRequest(BaseModel):
    prompt: str
    user_id: str = "user_01"
    model: str = "gemini-2.5-flash"

@app.post("/chat")
def generate_with_tracking(req: PromptRequest):
    if not req.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")

    # 1. Check budget guardrail before making API call
    current_metrics = get_summary_metrics()
    if current_metrics["total_cost_usd"] >= DAILY_BUDGET_USD:
        raise HTTPException(
            status_code=429,
            detail=f"Budget cap of ${DAILY_BUDGET_USD:.2f} reached. Request blocked."
        )

    # 2. Measure latency and call Gemini
    start_time = time.perf_counter()
    response = client.models.generate_content(
        model=req.model,
        contents=req.prompt
    )
    latency_ms = (time.perf_counter() - start_time) * 1000

    # 3. Extract exact token counts from usage_metadata
    usage = response.usage_metadata
    prompt_tokens = usage.prompt_token_count or 0
    output_tokens = usage.candidates_token_count or 0
    total_tokens = usage.total_token_count or (prompt_tokens + output_tokens)

    # 4. Log to SQLite and calculate cost
    cost_usd, cost_inr = log_usage(
        user_id=req.user_id,
        model=req.model,
        prompt_tokens=prompt_tokens,
        output_tokens=output_tokens,
        total_tokens=total_tokens,
        latency_ms=latency_ms
    )

    return {
        "response": response.text,
        "usage_receipt": {
            "user_id": req.user_id,
            "model": req.model,
            "prompt_tokens": prompt_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "cost_usd": cost_usd,
            "cost_inr": cost_inr,
            "latency_ms": round(latency_ms, 2)
        }
    }

@app.get("/metrics")
def get_usage_dashboard():
    metrics = get_summary_metrics()
    metrics["budget_limit_usd"] = DAILY_BUDGET_USD
    metrics["remaining_budget_usd"] = round(max(0.0, DAILY_BUDGET_USD - metrics["total_cost_usd"]), 6)
    return metrics
