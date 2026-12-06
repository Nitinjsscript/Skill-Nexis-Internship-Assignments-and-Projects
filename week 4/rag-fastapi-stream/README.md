# Streaming RAG Chatbot Web Service with FastAPI

A Retrieval-Augmented Generation (RAG) chatbot deployed as a RESTful web service using **FastAPI**, **ChromaDB**, and **Google Gemini 2.5 Flash**, featuring real-time token-by-token streaming responses.

## Features
- **Document Ingestion:** Parses `.pdf` and `.txt` documents (tested with `NIST.SP.1300.pdf`), splits text into overlapping chunks, and generates vector embeddings.
- **Persistent Vector Storage:** Uses **ChromaDB** for fast local semantic similarity search.
- **Real-Time Streaming:** Utilizes FastAPI's `StreamingResponse` (`transfer-encoding: chunked`) to stream LLM tokens as they are generated.
- **Hallucination Guardrails:** Enforces strict context-grounded responses based solely on retrieved document chunks.
- **Containerized Deployment:** Includes a `Dockerfile` for portable cloud deployment.

## Tech Stack
- **Backend Framework:** FastAPI & Uvicorn
- **Vector Database:** ChromaDB
- **LLM SDK:** Google GenAI (`gemini-2.5-flash`)
- **Document Processing:** PyPDF
- **Containerization:** Docker

## Project Structure
```text
├── data/               # Source documents (e.g., NIST.SP.1300.pdf)
├── chroma_db/          # Persistent ChromaDB vector store
├── ingest.py           # Document chunking and vector indexing script
├── main.py             # FastAPI web service with streaming /chat endpoint
├── Dockerfile          # Container configuration for deployment
├── requirements.txt    # Python dependencies
└── .env                # Environment variables (GEMINI_API_KEY)
```

## Setup & Local Execution

### 1. Install Dependencies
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

### 3. Ingest Documents
Place your PDF or text files inside the `data/` directory and run:
```bash
python ingest.py
```

### 4. Start the FastAPI Server
```bash
uvicorn main:app --reload
```
- **Interactive API Docs:** `http://127.0.0`

### 5. Test Streaming Endpoint
```bash
curl -N -X POST "http://127.0.0" \
     -H "Content-Type: application/json" \
     -d '{"question": "What is the purpose of NIST SP 1300?", "top_k": 5}'
```

## Docker Deployment
Build and run the containerized web service:
```bash
docker build -t rag-fastapi-stream .
docker run -p 8000:8000 --env-file .env rag-fastapi-stream
```
