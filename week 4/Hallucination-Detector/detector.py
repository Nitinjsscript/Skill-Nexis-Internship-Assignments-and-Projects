import os
import re
from dotenv import load_dotenv
import chromadb
from pypdf import PdfReader
from google import genai
from sentence_transformers import CrossEncoder

load_dotenv()

# Initialize Gemini, ChromaDB, and the local NLI Cross-Encoder model
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="nist_sources")

print("Loading NLI Hallucination Detection model...")
nli_model = CrossEncoder("cross-encoder/nli-deberta-v3-base")

def ensure_indexed():
    if collection.count() > 0:
        return
    for filename in os.listdir("data"):
        if filename.endswith(".pdf"):
            reader = PdfReader(os.path.join("data", filename))
            text = "\n".join([page.extract_text() or "" for page in reader.pages])
            chunks = [text[i:i+1000] for i in range(0, len(text), 850)]
            ids = [f"{filename}_{i}" for i in range(len(chunks))]
            collection.upsert(documents=chunks, ids=ids)
            print(f"Indexed {len(chunks)} source chunks from {filename}")

def retrieve_sources(query: str, top_k: int = 4) -> list[str]:
    results = collection.query(query_texts=[query], n_results=top_k)
    return results.get("documents", [[]])[0]

def split_into_claims(text: str) -> list[str]:
    # Split response into individual sentences/claims
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s.strip() for s in sentences if len(s.strip()) > 10]

def verify_output(llm_output: str, source_chunks: list[str]) -> dict:
    claims = split_into_claims(llm_output)
    if not claims or not source_chunks:
        return {"groundedness_score": 0.0, "hallucination_detected": True, "claims": []}

    label_mapping = ["Contradiction", "Entailment", "Neutral"]
    claim_results = []
    supported_count = 0

    for claim in claims:
        # Compare the claim against every retrieved source chunk
        pairs = [(chunk, claim) for chunk in source_chunks]
        scores = nli_model.predict(pairs)

        # Find the highest Entailment score across all source chunks
        best_entailment_score = -999.0
        best_label = "Neutral"
        best_source = ""

        for idx, score_vec in enumerate(scores):
            pred_label = label_mapping[score_vec.argmax()]
            entailment_logit = float(score_vec[1])  # Index 1 is Entailment
            if entailment_logit > best_entailment_score:
                best_entailment_score = entailment_logit
                best_label = pred_label
                best_source = source_chunks[idx][:180] + "..."

        is_supported = best_label == "Entailment"
        if is_supported:
            supported_count += 1

        claim_results.append({
            "claim": claim,
            "status": "SUPPORTED" if is_supported else f"HALLUCINATED ({best_label})",
            "entailment_score": round(best_entailment_score, 3),
            "matched_source_snippet": best_source
        })

    groundedness_score = round(supported_count / len(claims), 2)
    return {
        "groundedness_score": groundedness_score,
        "hallucination_detected": groundedness_score < 1.0,
        "total_claims": len(claims),
        "supported_claims": supported_count,
        "breakdown": claim_results
    }
