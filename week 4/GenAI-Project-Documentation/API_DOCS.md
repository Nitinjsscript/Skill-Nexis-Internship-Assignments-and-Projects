# API Reference Documentation

**Base URL (Local):** `http://127.0.0.1:8000`  
**Interactive Swagger UI:** `http://127.0.0`  
**Interactive ReDoc UI:** `http://127.0.0`

---

## Endpoints Overview

| Method | Endpoint | Description | Response Type |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Health check and service metadata | `application/json` |
| `POST` | `/chat` | Query the RAG knowledge base with live token streaming | `text/plain` (Chunked Stream) |

---

## 1. Health Check
`GET /`

Verifies that the FastAPI web service is live and reachable.

### Example Response (`200 OK`)
```json
{
  "status": "online",
  "service": "Streaming RAG Chatbot API",
  "docs_url": "/docs"
}
```

---

## 2. Streaming RAG Chat
`POST /chat`

Retrieves the top `k` relevant chunks from ChromaDB and streams a context-grounded answer token-by-token.

### Request Headers

| Header | Value | Required |
| :--- | :--- | :--- |
| `Content-Type` | `application/json` | Yes |

### Request Body Schema

| Field | Type | Default | Required | Description |
| :--- | :--- | :--- | :--- | :--- |
| `question` | `string` | — | **Yes** | The natural language question to ask the knowledge base. |
| `top_k` | `integer` | `3` | No | Number of top matching document chunks to retrieve (`1` to `10`). |

### Example Request (`curl`)
```bash
curl -N -X POST "http://127.0.0" \
     -H "Content-Type: application/json" \
     -d '{"question": "What is the Protect Function in NIST CSF 2.0?", "top_k": 4}'
```

### Example Request (Python)
```python
import requests

url = "http://127.0.0"
payload = {
    "question": "What is the Protect Function in NIST CSF 2.0?",
    "top_k": 4
}

with requests.post(url, json=payload, stream=True) as response:
    for chunk in response.iter_content(chunk_size=None, decode_unicode=True):
        if chunk:
            print(chunk, end="", flush=True)
```

---

## HTTP Status & Error Codes

| Status Code | Meaning | Cause |
| :--- | :--- | :--- |
| `200 OK` | Success | Stream initiated successfully (`transfer-encoding: chunked`). |
| `400 Bad Request` | Empty Input | The `question` string was empty or whitespace only. |
| `422 Unprocessable Entity` | Validation Error | Missing `question` field or invalid data type (e.g., `top_k` is not an integer). |
| `500 Internal Server Error` | Server / API Failure | Missing `GEMINI_API_KEY` or upstream Gemini API connection error. |
