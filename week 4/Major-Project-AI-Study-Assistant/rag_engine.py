import os
import shutil
from dotenv import load_dotenv
import chromadb
from pypdf import PdfReader
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("GEMINI_API_KEY is missing from .env")

client = genai.Client(api_key=api_key)
DB_PATH = "./chroma_db"
ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}

# In-memory store of full document text per page for summaries & quiz generation
DOCUMENT_STORE: dict[str, list[dict]] = {}

def get_collection():
    chroma_client = chromadb.PersistentClient(path=DB_PATH)
    return chroma_client.get_or_create_collection(name="study_assistant_kb")

def validate_and_parse_file(file_path: str) -> tuple[bool, str, list[dict]]:
    """Validates file type, readability, and non-empty text content."""
    if not os.path.exists(file_path):
        return False, f"File not found: {file_path}", []

    filename = os.path.basename(file_path)
    ext = os.path.splitext(filename)[1].lower()

    if ext not in ALLOWED_EXTENSIONS:
        return False, f"Unsupported file format '{ext}' for {filename}. Only PDF, TXT, and MD are allowed.", []

    pages_data = []
    try:
        if ext == ".pdf":
            reader = PdfReader(file_path)
            if len(reader.pages) == 0:
                return False, f"Invalid PDF '{filename}': contains 0 pages.", []
            for idx, page in enumerate(reader.pages, start=1):
                text = (page.extract_text() or "").strip()
                if text:
                    pages_data.append({"page": idx, "text": text})
        else:
            with open(file_path, "r", encoding="utf-8", errors="strict") as f:
                text = f.read().strip()
            if text:
                # Split longer plain-text notes into logical ~1500-char virtual pages
                for i in range(0, len(text), 1500):
                    pages_data.append({"page": (i // 1500) + 1, "text": text[i:i+1500]})

        if not pages_data:
            return False, f"Invalid upload '{filename}': no readable text found (file may be empty or scanned image-only).", []

        return True, f"Loaded '{filename}' ({len(pages_data)} page(s))", pages_data

    except Exception as e:
        return False, f"Error reading '{filename}': {str(e)}", []

def ingest_documents(file_paths: list[str], reset_db: bool = True) -> tuple[str, list[str]]:
    """Validates and indexes uploaded study documents into ChromaDB."""
    if not file_paths:
        return "⚠️ Please upload at least one document.", list(DOCUMENT_STORE.keys())

    if reset_db:
        DOCUMENT_STORE.clear()
        if os.path.exists(DB_PATH):
            shutil.rmtree(DB_PATH)

    collection = get_collection()
    status_messages = []
    all_chunks, all_metas, all_ids = [], [], []
    chunk_counter = 0

    for path in file_paths:
        is_valid, msg, pages_data = validate_and_parse_file(path)
        status_messages.append(("✅ " if is_valid else "❌ ") + msg)

        if not is_valid:
            continue

        filename = os.path.basename(path)
        DOCUMENT_STORE[filename] = pages_data

        for p in pages_data:
            text = p["text"]
            for start in range(0, len(text), 800):
                chunk = text[start:start + 1000].strip()
                if chunk:
                    all_chunks.append(chunk)
                    all_metas.append({"source": filename, "page": p["page"]})
                    all_ids.append(f"doc_chunk_{chunk_counter}")
                    chunk_counter += 1

    if all_chunks:
        collection.upsert(documents=all_chunks, metadatas=all_metas, ids=all_ids)

    loaded_docs = list(DOCUMENT_STORE.keys())
    if len(loaded_docs) < 3:
        status_messages.append(
            f"\n⚠️ Note: Currently {len(loaded_docs)} valid document(s) loaded. Upload at least 3 documents to meet full project requirements."
        )
    else:
        status_messages.append(f"\n🎉 Ready! {len(loaded_docs)} documents indexed ({len(all_chunks)} total chunks).")

    return "\n".join(status_messages), loaded_docs

def answer_question(question: str, top_k: int = 5) -> str:
    """Retrieves relevant chunks and generates an answer with document and page references."""
    if not question or not question.strip():
        return "⚠️ Please enter a non-empty question."

    if not DOCUMENT_STORE:
        return "⚠️ No documents are currently loaded. Please load your study documents first."

    collection = get_collection()
    if collection.count() == 0:
        return "⚠️ Knowledge base is empty. Please load valid documents first."

    results = collection.query(query_texts=[question], n_results=min(top_k, collection.count()))
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]

    context_blocks = []
    unique_refs = []
    for doc, meta in zip(docs, metas):
        ref_label = f"{meta['source']} (Page {meta['page']})"
        context_blocks.append(f"[Source: {ref_label}]\n{doc}")
        if ref_label not in unique_refs:
            unique_refs.append(ref_label)

    context_str = "\n\n---\n\n".join(context_blocks)

    prompt = f"""You are an AI Study & Knowledge Assistant. Answer the student's question strictly using ONLY the provided course document excerpts below.

Rules:
1. Cite the document name and page number inline when stating facts, e.g., (NIST_SP_1300.pdf, Page 2).
2. If the answer is NOT present in the provided excerpts, you MUST reply exactly with:
"I could not find information about this in your uploaded study documents."
3. Do not guess or use outside knowledge.

Course Excerpts:
{context_str}

Student Question: {question}
"""
    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    answer_text = response.text.strip()

    if "could not find information about this" not in answer_text.lower():
        refs_formatted = "\n".join([f"- 📄 **{r}**" for r in unique_refs])
        return f"{answer_text}\n\n---\n**Sources Referenced:**\n{refs_formatted}"
    return answer_text

def summarize_document(doc_name: str) -> str:
    """Generates a structured study summary of a selected document."""
    if not doc_name or doc_name not in DOCUMENT_STORE:
        return "⚠️ Please select a valid loaded document first."

    pages = DOCUMENT_STORE[doc_name]
    combined_text = "\n\n".join([f"[Page {p['page']}]\n{p['text']}" for p in pages])[:25000]

    prompt = f"""Create a clear, structured study summary of the document '{doc_name}'.
Include:
1. **Overview / Main Purpose**
2. **Key Concepts & Definitions** (with page references where applicable)
3. **Important Takeaways for Exam Revision**

Document Content:
{combined_text}
"""
    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    return response.text.strip()

def generate_practice_questions(doc_name: str) -> str:
    """Generates exactly 5 practice questions with answers from the selected document."""
    if not doc_name or doc_name not in DOCUMENT_STORE:
        return "⚠️ Please select a valid loaded document first."

    pages = DOCUMENT_STORE[doc_name]
    combined_text = "\n\n".join([f"[Page {p['page']}]\n{p['text']}" for p in pages])[:25000]

    prompt = f"""Based strictly on the study material in '{doc_name}', generate exactly 5 practice questions to test a student's understanding.

Format requirements:
- Include 3 Multiple-Choice Questions (with options A, B, C, D) and 2 Short-Answer Questions.
- Provide a clearly separated **Answer Key with Page References** at the bottom.

Study Material:
{combined_text}
"""
    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    return response.text.strip()
