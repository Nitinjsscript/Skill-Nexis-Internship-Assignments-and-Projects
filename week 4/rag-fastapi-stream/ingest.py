import os
import chromadb
from pypdf import PdfReader

chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="knowledge_base")

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

def ingest_file(file_path: str):
    if file_path.endswith(".pdf"):
        reader = PdfReader(file_path)
        full_text = "\n".join([page.extract_text() or "" for page in reader.pages])
    elif file_path.endswith(".txt"):
        with open(file_path, "r", encoding="utf-8") as f:
            full_text = f.read()
    else:
        return

    chunks = chunk_text(full_text)
    if not chunks:
        print(f"No readable text found in {file_path}")
        return

    ids = [f"{os.path.basename(file_path)}_chunk_{i}" for i in range(len(chunks))]
    collection.upsert(documents=chunks, ids=ids)
    print(f"Indexed {len(chunks)} chunks from {os.path.basename(file_path)}")

if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    files = os.listdir("data")
    if not files:
        print("Your 'data' folder is empty! Add a .pdf or .txt file first.")
    for filename in files:
        ingest_file(os.path.join("data", filename))
