# GenAI Project Documentation & API Specification

Comprehensive architectural documentation, visual sequence diagrams, and OpenAPI specifications for the **Streaming RAG Chatbot Web Service**.

## Documentation Index
- **[System Architecture (`ARCHITECTURE.md`)](./ARCHITECTURE.md):** End-to-end RAG ingestion/inference flowcharts, request sequence diagrams, and design trade-offs.
- **[API Reference (`API_DOCS.md`)](./API_DOCS.md):** Complete endpoint documentation, request/response schemas, `curl` & Python client examples, and HTTP error codes.
- **[Interactive OpenAPI Spec (`main.py`)](./main.py):** Runnable FastAPI specification server providing live Swagger UI (`/docs`) and ReDoc (`/redoc`).

## High-Level Architecture Overview

```mermaid
flowchart LR
    PDF[PDF / TXT Docs] -->|Chunk & Embed| Chroma[(ChromaDB)]
    User[Client App] -->|POST /chat| FastAPI[FastAPI Service]
    FastAPI <-->|Retrieve Context| Chroma
    FastAPI <-->|Stream Tokens| Gemini[Gemini 2.5 Flash]
```

## Viewing Interactive API Docs Locally

1. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Start the documentation server:
   ```bash
   uvicorn main:app --reload
   ```
3. Open your browser to view the interactive API specifications:
   - **Swagger UI:** `http://127.0.0`
   - **ReDoc UI:** `http://127.0.0`
   - **Raw OpenAPI JSON Schema:** `http://127.0.0`
