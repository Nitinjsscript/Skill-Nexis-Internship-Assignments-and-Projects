# NEXIS AI — Production GenAI Platform (Education & Cybersecurity Assistant)

A full-stack, cloud-deployable **Education & Cybersecurity AI Assistant** built upon the **NEXIS SOLUTIONS LLMs** foundational architecture, powered by **FastAPI**, **ChromaDB**, **SQLite**, and **Google Gemini 2.5 Flash**. The platform unifies retrieval-augmented generation (RAG), multi-turn conversational memory, multimodal inputs (text, PDF, and image), dual-layer safety guardrails, real-time token streaming, JWT user authentication, and a live token/cost analytics dashboard.

---

## System Architecture

```mermaid
flowchart LR
    Client[Web Client<br/>HTML / JS UI] -->|HTTPS + JWT + FormData<br/>Text + Image + PDF| Gateway[FastAPI Server<br/>main.py]
    Gateway -->|Input Safety & Injection Check| Guard[Safety Guardrails<br/>guardrails.py]
    Guard -->|Allowed| RAG[Multimodal RAG Engine<br/>rag_service.py]
    RAG <-->|Semantic Vector Search| Chroma[(ChromaDB<br/>PDF / TXT Chunks)]
    RAG <-->|Auth, Chat Memory & Logs| SQLite[(SQLite DB<br/>Users & Analytics)]
    RAG <-->|Streaming Inference| Gemini[Google Gemini 2.5 Flash]
```

---

## Core Features
- **Domain-Specific RAG Pipeline (Education):** Parses educational PDFs and study notes (pre-loaded with `NIST_SP_1300.pdf`), indexes chunks into **ChromaDB**, and returns answers with document and page references.
- **Multimodal Support (Text + PDF + Image):** Processes natural language queries alongside uploaded course PDFs and visual diagrams/screenshots (`.png`, `.jpg`, `.webp`).
- **Conversational Memory:** Persists user session messages in **SQLite** (`chat_history`) so follow-up questions retain context across turns.
- **Dual-Layer Safety Guardrails:** Blocks prompt injections, system-prompt extraction attempts, and unsafe exploit queries at both the regex input filter (`guardrails.py`) and system-prompt level (`rag_service.py`).
- **Real-Time Streaming Responses:** Streams LLM tokens incrementally to the browser via FastAPI's `StreamingResponse` (`transfer-encoding: chunked`).
- **User Authentication:** Secures endpoints using `bcrypt` password hashing and **JWT Bearer tokens** (`PyJWT`).
- **Usage & Cost Analytics Dashboard:** Logs exact prompt tokens, output tokens, USD/INR costs, multimodal query counts, and latency (`ms`) per request into SQLite.
- **Cloud Deployment Ready:** Containerized with `Dockerfile` for one-click deployment on **Railway**, **Render**, or **AWS**.

---

## Tech Stack
- **Backend & Streaming:** FastAPI, Uvicorn, Python-Multipart
- **LLM & Multimodal Engine:** Google GenAI SDK (`gemini-2.5-flash`), Pillow
- **Vector Store & Parsing:** ChromaDB (`PersistentClient`), PyPDF
- **Database & Security:** SQLite3, Passlib (`bcrypt`), PyJWT, Python-Dotenv
- **Frontend & Containerization:** Vanilla HTML5/CSS3/JS (`static/index.html`), Docker

---

## Project Structure
```text
NEXIS-GenAI-Platform/
├── sample_docs/
│   └── NIST_SP_1300.pdf          # Pre-loaded Cybersecurity & Education guide
├── static/
│   └── index.html                # Web UI (Auth, Multimodal Streaming Chat, Analytics)
├── database.py                   # SQLite schemas (Users, Chat History, Usage Analytics)
├── guardrails.py                 # Input safety filter & prompt-injection detection
├── rag_service.py                # ChromaDB indexing, memory, multimodal & streaming engine
├── main.py                       # FastAPI REST endpoints & static file serving
├── Dockerfile                    # Production container specification
├── requirements.txt              # Python dependencies
├── .gitignore                    # Excludes .env, venv/, chroma_db/, and local SQLite DB
└── README.md                     # Project documentation
```

---

## Setup & Local Execution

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
Create a `.env` file in the root directory:
```env
GEMINI_API_KEY=your_gemini_api_key_here
SECRET_KEY=your_custom_jwt_secret_key
```

### 3. Run the Application Locally
```bash
uvicorn main:app --reload
```
- **Web Interface:** `http://127.0.0.1:8000`
- **Interactive API Docs (Swagger):** `http://127.0.0`

---

## REST API Endpoints Summary

| Method | Endpoint | Auth Required | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | No | Serves the interactive web frontend (`static/index.html`). |
| `POST` | `/auth/register` | No | Registers a new user account and returns a JWT token. |
| `POST` | `/auth/login` | No | Authenticates an existing user and returns a JWT token. |
| `POST` | `/documents/upload` | **Yes (Bearer)** | Uploads and indexes a `.pdf`, `.txt`, or `.md` document into ChromaDB. |
| `POST` | `/chat/stream` | **Yes (Bearer)** | Runs safety guardrails, retrieves context + memory, and streams multimodal responses. |
| `GET` | `/analytics` | **Yes (Bearer)** | Returns total queries, token counts, USD/INR cost, and average latency. |

---

## Cloud Deployment (Render / Railway)
1. Push this repository to GitHub.
2. Create a new Web Service on **Railway** or **Render** connected to the repository (set root directory to `week 4/NEXIS-GenAI-Platform` and runtime to **Docker**).
3. Add `GEMINI_API_KEY` and `SECRET_KEY` in the platform's **Environment Variables** tab and deploy to obtain your public `https://` URL.

---

## Foundation & Attribution
Built upon the **NEXIS SOLUTIONS LLMs** foundational curriculum and codebase architecture.

## Live Deployment
- **Live Web App:** https://nexis-genai-platform.onrender.com/
- **Interactive API Docs (Swagger):** https://onrender.com
