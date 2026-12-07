import os
import gradio as gr
from rag_engine import (
    ingest_documents,
    answer_question,
    summarize_document,
    generate_practice_questions
)

# Pre-load sample documents on startup if available
SAMPLE_DIR = "sample_docs"
initial_files = [
    os.path.join(SAMPLE_DIR, f)
    for f in sorted(os.listdir(SAMPLE_DIR))
    if os.path.isfile(os.path.join(SAMPLE_DIR, f))
] if os.path.exists(SAMPLE_DIR) else []

initial_status, initial_docs = ingest_documents(initial_files, reset_db=True) if initial_files else ("No documents loaded yet.", [])

def handle_upload(files):
    if not files:
        return "⚠️ No files selected. Please upload at least 3 PDF or TXT files.", gr.update(), gr.update()
    file_paths = [f.name if hasattr(f, "name") else f for f in files]
    status, doc_list = ingest_documents(file_paths, reset_db=True)
    default_val = doc_list[0] if doc_list else None
    return (
        status,
        gr.update(choices=doc_list, value=default_val),
        gr.update(choices=doc_list, value=default_val)
    )

def chat_fn(message, history):
    return answer_question(message, top_k=10)

with gr.Blocks(title="AI Study & Knowledge Assistant", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 📚 AI Study & Knowledge Assistant")
    gr.Markdown("Upload your course notes (PDF/TXT), ask questions with page citations, generate document summaries, and create practice quizzes.")

    with gr.Accordion("📂 Step 1: Manage Study Documents (Upload 3+ PDF/TXT Files)", open=True):
        file_uploader = gr.File(
            label="Upload Course Notes (.pdf, .txt, .md)",
            file_count="multiple"
        )
        upload_btn = gr.Button("Index Uploaded Documents", variant="primary")
        status_box = gr.Textbox(label="Ingestion & Validation Status", value=initial_status, lines=5, interactive=False)

    with gr.Tabs():
        # Tab 1: Cited Q&A Chat Interface
        with gr.TabItem("💬 Ask Questions (Cited Chat)"):
            gr.ChatInterface(
                fn=chat_fn,
                examples=[
                    "What are the six Core Functions of NIST CSF 2.0?",
                    "Summarize the key concepts across my uploaded study notes.",
                    "What is the mandatory fine charged by NIST for non-compliance?"
                ]
            )

        # Tab 2: Document Summarizer
        with gr.TabItem("📝 Document Summary"):
            summary_dropdown = gr.Dropdown(
                label="Select a Loaded Document",
                choices=initial_docs,
                value=initial_docs[0] if initial_docs else None
            )
            summary_btn = gr.Button("Generate Study Summary", variant="primary")
            summary_output = gr.Markdown(label="Summary")
            summary_btn.click(fn=summarize_document, inputs=summary_dropdown, outputs=summary_output)

        # Tab 3: 5 Practice Questions Generator
        with gr.TabItem("🎯 5 Practice Questions"):
            quiz_dropdown = gr.Dropdown(
                label="Select a Loaded Document",
                choices=initial_docs,
                value=initial_docs[0] if initial_docs else None
            )
            quiz_btn = gr.Button("Generate 5 Practice Questions", variant="primary")
            quiz_output = gr.Markdown(label="Practice Quiz")
            quiz_btn.click(fn=generate_practice_questions, inputs=quiz_dropdown, outputs=quiz_output)

    upload_btn.click(
        fn=handle_upload,
        inputs=file_uploader,
        outputs=[status_box, summary_dropdown, quiz_dropdown]
    )

if __name__ == "__main__":
    demo.launch()
