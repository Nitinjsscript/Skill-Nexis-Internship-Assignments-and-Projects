Assignment 4: AI Assistant Evaluation

An automated evaluation benchmark for a Retrieval-Augmented Generation (RAG) AI Assistant built with ChromaDB, Google Gemini (gemini-2.5-flash), and PyPDF. It evaluates the assistant across a structured 20-question test set (NIST.SP.1300.pdf) and generates a detailed quantitative scorecard (evaluation_report.md) and raw audit log (evaluation_results.csv).

Benchmark Structure (test_set.json)

• 10 Direct Factoid Questions (direct): Tests single-passage retrieval precision and exact fact extraction.
• 5 Multi-Passage Questions (multi_passage): Tests top_k retrieval breadth and synthesis across multiple document sections.
• 5 Absent / Unanswerable Questions (absent): Tests hallucination resistance and verifies that the assistant appropriately declines out-of-scope queries.

Evaluation Metrics Recorded

• Answer Correctness: Verifies whether generated answers match expected ground-truth concepts or cleanly refuse unanswerable questions.
• Source Retrieval Accuracy: Checks whether the retrieved ChromaDB chunks contain the ground-truth source evidence and logs exact page numbers.
• Appropriate Refusal Rate: Measures how reliably the assistant declines unsupported questions without fabricating information.
• Response Time (Latency): Tracks end-to-end retrieval and generation latency in milliseconds (ms) per query.

Project Structure

Show Code
Download diagram SVG

Setup & Execution


1. Create Virtual Environment & Install Dependencies

bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
Use code with caution.

2. Configure Environment Variables

Create a .env file in the project root:
env
GEMINI_API_KEY=your_gemini_api_key_here
Use code with caution.

3. Run the Evaluation Benchmark

bash
python evaluate.py
Use code with caution.
This runs all 20 questions against NIST.SP.1300.pdf and automatically outputs evaluation_results.csv and evaluation_report.md.