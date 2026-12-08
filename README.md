# Skill Nexis — GenAI & LLM Engineering Internship

A comprehensive collection of assignments, mini-projects, production AI systems, evaluation benchmarks, and major capstone projects completed across **Weeks 1 to 4** of the **Skill Nexis GenAI Internship**.

---

## Live Deployments & Demonstrations
- **Live Cloud Web App (NEXIS AI Production Platform):** https://onrender.com
- **Interactive Swagger API Docs:** https://onrender.com
- **Major Project Video Walkthrough:** [Watch 2–3 Minute Demo on Google Drive](./week%204/README.md) *(see `week 4/README.md` for direct Drive link)*

---

## Repository Structure & Weekly Curriculum

| Week | Folder | Focus Area | Key Modules & Deliverables |
| :--- | :--- | :--- | :--- |
| **Week 1** | **[`week 1/`](./week%201)** | Python & LLM Foundations | Core Python programming exercises, data structures, API basics, and foundational scripts. |
| **Week 2** | **[`week 2/`](./week%202)** | Prompt Engineering & RAG Basics | Structured prompting, document chunking, embeddings, and vector search fundamentals. |
| **Week 3** | **[`week 3/`](./week%203)** | Advanced RAG & Multi-Agent Systems | Multi-agent AI research assistant, tool-use workflows, and retrieval pipelines. |
| **Week 4** | **[`week 4/`](./week%204)** | Production GenAI, Evaluation & Deployment | FastAPI streaming RAG, NLI hallucination detection, token/cost tracking, OpenAPI architecture docs, 20-question evaluation benchmarks, and full-stack cloud deployment. |

---

## Week 4 Production & Capstone Highlights
- **[`rag-fastapi-stream/`](./week%204/rag-fastapi-stream):** Streaming RAG web service using FastAPI, ChromaDB, and Gemini 2.5 Flash.
- **[`Hallucination-Detector/`](./week%204/Hallucination-Detector):** Automated claim-level NLI cross-referencing guardrail (`cross-encoder/nli-deberta-v3-base`).
- **[`Cost-Token-Tracker/`](./week%204/Cost-Token-Tracker):** SQLite token telemetry, real-time USD/INR cost calculation, and budget cap enforcement.
- **[`GenAI-Project-Documentation/`](./week%204/GenAI-Project-Documentation):** Mermaid system architecture diagrams, REST API reference, and OpenAPI 3.1 specifications.
- **[`Assignment-4-AI-Assistant-Evaluation/`](./week%204/Assignment-4-AI-Assistant-Evaluation):** 20-question test suite (direct, multi-passage, absent) with automated scoring reports.
- **[`Major-Project-AI-Study-Assistant/`](./week%204/Major-Project-AI-Study-Assistant):** Gradio multi-document study assistant with page citations, summaries, 5-question quizzes, and evaluation report.
- **[`NEXIS-GenAI-Platform/`](./week%204/NEXIS-GenAI-Platform):** Authenticated full-stack multimodal RAG platform (text, PDF, image) with conversational memory, safety guardrails, and live analytics deployed on Render.

---

## Tech Stack Across the Internship
- **LLMs & Embeddings:** Google GenAI (`gemini-2.5-flash`, `gemini-embedding-001`), Sentence-Transformers (`DeBERTa-v3`)
- **Vector Databases & Storage:** ChromaDB, SQLite3
- **Backend & Frontend Frameworks:** FastAPI, Uvicorn, Gradio, HTML5/CSS3/JavaScript
- **Security, DevOps & Evaluation:** JWT (`PyJWT`), `bcrypt`, Docker, Render Cloud, Python Evaluation Benchmarks
