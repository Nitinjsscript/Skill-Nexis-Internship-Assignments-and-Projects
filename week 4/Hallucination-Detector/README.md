# RAG Hallucination Detection System

An automated fact-checking guardrail for Retrieval-Augmented Generation (RAG) pipelines built with **FastAPI**, **ChromaDB**, **Google Gemini**, and **DeBERTa-v3 Natural Language Inference (NLI)**. It decomposes LLM outputs into individual claims and cross-references each statement against source documents (`NIST.SP.1300.pdf`) to detect unsupported or hallucinated information.

## Features
- **Claim-Level Decomposition:** Splits generated LLM responses into individual factual sentences for granular verification.
- **Local NLI Cross-Referencing:** Uses `cross-encoder/nli-deberta-v3-base` to evaluate **Entailment**, **Neutral**, and **Contradiction** scores between each claim and retrieved source chunks—without incurring extra LLM API costs.
- **Groundedness Scoring:** Computes an overall `groundedness_score` (`0.0` to `1.0`) and flags responses whenever `hallucination_detected` is `true`.
- **Dual FastAPI Endpoints:**
  - `POST /ask-and-verify`: Generates a RAG response from Gemini 2.5 Flash and automatically verifies it against source chunks.
  - `POST /verify-custom`: Audits any arbitrary LLM output against the knowledge base to test hallucination detection directly.

## Tech Stack
- **Web Framework:** FastAPI & Uvicorn
- **NLI Verification Model:** Sentence-Transformers (`cross-encoder/nli-deberta-v3-base`) & PyTorch
- **Vector Database:** ChromaDB
- **LLM Generation:** Google GenAI (`gemini-2.5-flash`)
- **Document Parsing:** PyPDF

## Project Structure
```text
Hallucination-Detector/
├── data/               # Source documents (e.g., NIST.SP.1300.pdf)
├── chroma_db/          # Auto-generated persistent vector store
├── detector.py         # Chunking, retrieval, claim splitting, and NLI cross-referencing
├── main.py             # FastAPI web service (/ask-and-verify & /verify-custom)
├── requirements.txt    # Python dependencies
├── .gitignore          # Excludes .env, venv/, and local cache
└── .env                # Environment variables (GEMINI_API_KEY)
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

### 3. Run the FastAPI Verification Server
Place your reference PDF inside `data/` and start the server (indexing runs automatically on startup):
```bash
uvicorn main:app --reload
```
- **Interactive Swagger UI:** `http://127.0.0`

## Example API Usage (`POST /verify-custom`)

### Request
```json
{
  "question": "What is the Protect Function in NIST CSF 2.0?",
  "llm_output": "The Protect Function supports the ability to use safeguards to prevent or reduce cybersecurity risks. It also requires companies to pay a mandatory \$50,000 fine to NIST every year.",
  "top_k": 4
}
```

### Response
```json
{
  "question": "What is the Protect Function in NIST CSF 2.0?",
  "tested_output": "The Protect Function supports the ability to use safeguards to prevent or reduce cybersecurity risks. It also requires companies to pay a mandatory \$50,000 fine to NIST every year.",
  "verification_report": {
    "groundedness_score": 0.5,
    "hallucination_detected": true,
    "total_claims": 2,
    "supported_claims": 1,
    "breakdown": [
      {
        "claim": "The Protect Function supports the ability to use safeguards to prevent or reduce cybersecurity risks.",
        "status": "SUPPORTED",
        "entailment_score": 4.159
      },
      {
        "claim": "It also requires companies to pay a mandatory \$50,000 fine to NIST every year.",
        "status": "HALLUCINATED (Neutral)",
        "entailment_score": -2.906
      }
    ]
  }
}
```
