# System Architecture — Streaming RAG Chatbot

This document details the system design, data pipelines, and component interactions of the **Streaming RAG Chatbot Web Service**.

---

## 1. End-to-End System Flow

The architecture separates **Offline Document Ingestion** (building the searchable knowledge base) from **Online Streaming Inference** (answering user queries in real time).

```mermaid
flowchart TD
    subgraph Phase1 ["Phase 1: Offline Document Ingestion (ingest.py)"]
        A[Source Documents<br/>PDF / TXT] --> B[Text Extraction<br/>PyPDF]
        B --> C[Chunking Engine<br/>500 chars / 50 overlap]
        C --> D[Embedding Generation<br/>Default Sentence Transformers]
        D --> E[(ChromaDB<br/>Persistent Vector Store)]
    end

    subgraph Phase2 ["Phase 2: Online Streaming Inference (main.py)"]
        F[Client / Frontend] -->|POST /chat + JSON Query| G[FastAPI Web Service]
        G -->|Semantic Search top_k| E
        E -->|Top Matching Chunks| G
        G -->|Context + Prompt| H[Google Gemini 2.5 Flash]
        H -->|Token-by-Token Stream| G
        G -->|StreamingResponse chunked| F
    end
```

---

## 2. API Request Sequence Diagram

This diagram illustrates the exact lifecycle of a single `POST /chat` HTTP request using chunked transfer encoding.

```mermaid
sequenceDiagram
    autonumber
    actor User as Client App
    participant API as FastAPI Server (/chat)
    participant DB as ChromaDB (Vector Store)
    participant LLM as Gemini 2.5 Flash

    User->>API: POST /chat {"question": "...", "top_k": 3}
    API->>API: Validate request payload (Pydantic)
    API->>DB: Query top_k nearest document chunks
    DB-->>API: Return relevant context snippets
    API->>LLM: Send grounded prompt (Context + Question)
    loop Token Generation
        LLM-->>API: Yield text chunk
        API-->>User: Stream chunk (transfer-encoding: chunked)
    end
```

---

## 3. Core Architectural Components

| Component | Technology | Responsibility |
| :--- | :--- | :--- |
| **API Gateway** | FastAPI & Uvicorn | Handles HTTP routing, Pydantic input validation, and asynchronous HTTP streaming (`StreamingResponse`). |
| **Document Parser** | PyPDF | Extracts raw text page-by-page from technical documents (e.g., `NIST.SP.1300.pdf`). |
| **Vector Database** | ChromaDB (`PersistentClient`) | Stores text chunks and vector embeddings locally on disk for low-latency semantic similarity search. |
| **Generation Engine** | Google GenAI (`gemini-2.5-flash`) | Synthesizes answers strictly grounded in retrieved context and yields tokens incrementally. |
| **Container Runtime** | Docker (`python:3.11-slim`) | Packages dependencies and application code into a portable, cloud-ready image. |

---

## 4. Key Design Decisions
- **Why Streaming (`StreamingResponse`)?** Standard LLM responses take 2–5 seconds to generate completely. Streaming yields the first tokens in under 500ms, dramatically improving perceived responsiveness.
- **Why Overlapping Chunks?** A 50-character overlap between 500-character chunks ensures sentences and key terms split at chunk boundaries retain their semantic meaning.
- **Why Strict System Prompting?** Instructing the model to answer *strictly* from retrieved context prevents hallucinations when users ask out-of-scope questions.
