import sqlite3
from datetime import datetime, timezone

DB_PATH = "nexis_platform.db"
INPUT_RATE_PER_1M = 0.15   # Gemini 2.5 Flash input ($/1M tokens)
OUTPUT_RATE_PER_1M = 0.60  # Gemini 2.5 Flash output ($/1M tokens)
USD_TO_INR = 84.50

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS usage_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            model TEXT NOT NULL,
            has_image INTEGER NOT NULL,
            prompt_tokens INTEGER NOT NULL,
            output_tokens INTEGER NOT NULL,
            cost_usd REAL NOT NULL,
            cost_inr REAL NOT NULL,
            latency_ms REAL NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def create_user(username: str, password_hash: str) -> bool:
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
            (username, password_hash, datetime.now(timezone.utc).isoformat())
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

def get_user(username: str):
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT id, username, password_hash FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return row

def save_message(username: str, role: str, content: str):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO chat_history (username, role, content, timestamp) VALUES (?, ?, ?, ?)",
        (username, role, content, datetime.now(timezone.utc).isoformat())
    )
    conn.commit()
    conn.close()

def get_recent_history(username: str, limit: int = 6) -> list[dict]:
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT role, content FROM chat_history WHERE username = ? ORDER BY id DESC LIMIT ?",
        (username, limit)
    ).fetchall()
    conn.close()
    return [{"role": r[0], "content": r[1]} for r in reversed(rows)]

def log_usage(username: str, model: str, has_image: bool, prompt_tokens: int, output_tokens: int, latency_ms: float):
    cost_usd = round((prompt_tokens / 1e6) * INPUT_RATE_PER_1M + (output_tokens / 1e6) * OUTPUT_RATE_PER_1M, 8)
    cost_inr = round(cost_usd * USD_TO_INR, 6)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        INSERT INTO usage_logs (username, model, has_image, prompt_tokens, output_tokens, cost_usd, cost_inr, latency_ms, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (username, model, int(has_image), prompt_tokens, output_tokens, cost_usd, cost_inr, round(latency_ms, 2), datetime.now(timezone.utc).isoformat()))
    conn.commit()
    conn.close()

def get_analytics(username: str) -> dict:
    conn = sqlite3.connect(DB_PATH)
    totals = conn.execute("""
        SELECT COUNT(*), COALESCE(SUM(prompt_tokens),0), COALESCE(SUM(output_tokens),0),
               COALESCE(SUM(cost_usd),0), COALESCE(SUM(cost_inr),0), COALESCE(AVG(latency_ms),0),
               COALESCE(SUM(has_image),0)
        FROM usage_logs
    """).fetchone()

    recent = conn.execute("""
        SELECT username, has_image, prompt_tokens + output_tokens, cost_usd, cost_inr, latency_ms, timestamp
        FROM usage_logs ORDER BY id DESC LIMIT 10
    """).fetchall()
    conn.close()

    return {
        "total_requests": totals[0],
        "total_prompt_tokens": totals[1],
        "total_output_tokens": totals[2],
        "total_tokens": totals[1] + totals[2],
        "total_cost_usd": round(totals[3], 6),
        "total_cost_inr": round(totals[4], 4),
        "avg_latency_ms": round(totals[5], 2),
        "multimodal_image_queries": totals[6],
        "recent_logs": [
            {"user": r[0], "image": bool(r[1]), "tokens": r[2], "usd": r[3], "inr": r[4], "latency_ms": r[5], "time": r[6]}
            for r in recent
        ]
    }
