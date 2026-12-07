# Major Project: AI Study & Knowledge Assistant

An AI-powered study companion built with **Gradio**, **ChromaDB**, **Google Gemini (`gemini-2.5-flash`)**, and **PyPDF**. It allows students to load multiple course documents, ask questions with verifiable document and page citations, generate structured study summaries, create 5-question practice quizzes, and audit system performance using a 20-question evaluation benchmark.

## Key Features
- **Multi-Document Ingestion:** Loads and indexes 3+ text-based documents (`.pdf`, `.txt`, `.md`) with page-level metadata tracking.
- **Interactive Gradio Chat UI:** Clean multi-tab web interface for conversational Q&A, document summarization, and quiz generation.
- **Source & Page Citations:** Returns answers strictly grounded in uploaded study materials alongside exact `[Document Name (Page X)]` references.
- **Document Summarizer:** Generates structured exam-revision summaries (overview, key concepts, and takeaways) for any selected document.
- **5-Question Practice Quiz Generator:** Creates 3 multiple-choice questions and 2 short-answer questions with a complete answer key and page references.
- **Robust Error & Refusal Handling:** Validates file extensions and empty/corrupted uploads gracefully, and explicitly declines questions when information is absent from the documents.
- **20-Question Evaluation Suite:** Includes an automated benchmark (`evaluate.py`) testing 10 direct, 5 multi-passage, and 5 unanswerable queries, generating `evaluation_report.md` and `evaluation_results.csv`.

## Tech Stack
- **Frontend UI:** Gradio
- **LLM Engine:** Google GenAI SDK (`gemini-2.5-flash`)
- **Vector Database:** ChromaDB (`PersistentClient`)
- **Document Parsing:** PyPDF

## Project Structure
```text
Major-Project-AI-Study-Assistant/
├── sample_docs/                  # Sample course documents (3+ files)
│   ├── NIST_SP_1300.pdf          # NIST CSF 2.0 Small Business Quick-Start Guide
│   ├── Network_Security_Notes.txt # Module notes on CIA Triad, Protocols & Attacks
│   └── RAG_Systems_Notes.txt     # Chapter notes on RAG, Chunking & Evaluation
├── app.py                        # Gradio web application entry point
├── rag_engine.py                 # Validation, ChromaDB indexing, cited Q&A, summary & quiz logic
├── test_set.json                 # 20-question evaluation dataset (10 direct, 5 multi-passage, 5 absent)
├── evaluate.py                   # Automated benchmark runner & report generator
├── evaluation_report.md          # Generated evaluation scorecard & findings
├── evaluation_results.csv        # Generated per-question audit log
├── requirements.txt              # Python dependencies
├── .gitignore                    # Excludes .env, venv/, and local ChromaDB cache
└── README.md                     # Project documentation
```

## Setup & Local Execution

### 1. Clone & Create Virtual Environment
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file in the root directory and add your Gemini API key:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Launch the Gradio Study Assistant
```bash
python app.py
```
- Open **`http://127.0.0.1:7860`** in your browser. The three documents inside `sample_docs/` are automatically pre-loaded and indexed on startup, and you can also upload additional `.pdf`, `.txt`, or `.md` files via the UI.

### 4. Run the 20-Question Evaluation Benchmark
```bash
python evaluate.py
```
- Runs all 20 test cases across the loaded documents and outputs **`evaluation_report.md`** and **`evaluation_results.csv`**.

## Demonstration Walkthrough (2–3 Minutes)
1. **Document Loading & Validation:** Demonstrates indexing the 3 documents in `sample_docs/` and tests uploading an unsupported/empty file to verify graceful error handling.
2. **Cited Q&A & Missing Info Refusal:** Queries the chat interface for multi-document answers with page citations and tests an out-of-scope question to confirm hallucination refusal.
3. **Study Tools:** Generates a structured summary and 5 practice questions from a selected document.
4. **Evaluation Report:** Reviews the 20-question accuracy, source retrieval, refusal rate, and latency metrics in `evaluation_report.md`.
