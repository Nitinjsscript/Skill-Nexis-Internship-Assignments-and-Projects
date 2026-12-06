import sqlite3
from datetime import datetime, timezone

DB_PATH = "usage_logs.db"

# Pricing per 1,000,000 tokens (USD) for Gemini 2.5 Flash
PRICING_PER_1M = {
    "gemini-2.5-flash": {"input": 0.15, "output": 0.60},
    "gemini-2.5-flash-lite": {"input": 0.075, "output": 0.30},
}
USD_TO_INR = 84.50  # Approximate conversion rate for local reporting

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS token_usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            user_id TEXT NOT NULL,
            model TEXT NOT NULL,
            prompt_tokens INTEGER NOT NULL,
            output_tokens INTEGER NOT NULL,
            total_tokens INTEGER NOT NULL,
            cost_usd REAL NOT NULL,
            cost_inr REAL NOT NULL,
            latency_ms REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def calculate_cost(model: str, prompt_tokens: int, output_tokens: int) -> tuple[float, float]:
    rates = PRICING_PER_1M.get(model, PRICING_PER_1M["gemini-2.5-flash"])
    cost_usd = (prompt_tokens / 1_000_000) * rates["input"] + (output_tokens / 1_000_000) * rates["output"]
    cost_inr = cost_usd * USD_TO_INR
    return round(cost_usd, 8), round(cost_inr, 6)

def log_usage(user_id: str, model: str, prompt_tokens: int, output_tokens: int, total_tokens: int, latency_ms: float):
    cost_usd, cost_inr = calculate_cost(model, prompt_tokens, output_tokens)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO token_usage (timestamp, user_id, model, prompt_tokens, output_tokens, total_tokens, cost_usd, cost_inr, latency_ms)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now(timezone.utc).isoformat(),
        user_id,
        model,
        prompt_tokens,
        output_tokens,
        total_tokens,
        cost_usd,
        cost_inr,
        round(latency_ms, 2)
    ))
    conn.commit()
    conn.close()
    return cost_usd, cost_inr

def get_summary_metrics() -> dict:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            COUNT(*),
            COALESCE(SUM(prompt_tokens), 0),
            COALESCE(SUM(output_tokens), 0),
            COALESCE(SUM(total_tokens), 0),
            COALESCE(SUM(cost_usd), 0.0),
            COALESCE(SUM(cost_inr), 0.0),
            COALESCE(AVG(latency_ms), 0.0)
        FROM token_usage
    """)
    row = cursor.fetchone()

    cursor.execute("SELECT id, timestamp, user_id, model, total_tokens, cost_usd, cost_inr, latency_ms FROM token_usage ORDER BY id DESC LIMIT 10")
    recent_logs = [
        {
            "id": r[0],
            "timestamp": r[1],
            "user_id": r[2],
            "model": r[3],
            "total_tokens": r[4],
            "cost_usd": r[5],
            "cost_inr": r[6],
            "latency_ms": r[7]
        }
        for r in cursor.fetchall()
    ]
    conn.close()

    return {
        "total_requests": row[0],
        "total_prompt_tokens": row[1],
        "total_output_tokens": row[2],
        "total_tokens": row[3],
        "total_cost_usd": round(row[4], 6),
        "total_cost_inr": round(row[5], 4),
        "avg_latency_ms": round(row[6], 2),
        "recent_requests": recent_logs
    }
