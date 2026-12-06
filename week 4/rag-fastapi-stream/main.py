import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import chromadb
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("GEMINI_API_KEY is missing from your .env file")

app = FastAPI(title="Streaming RAG API")

client = genai.Client(api_key=api_key)
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="knowledge_base")

class ChatRequest(BaseModel):
    question: str
    top_k: int = 3

def retrieve_context(query: str, top_k: int) -> str:
    results = collection.query(query_texts=[query], n_results=top_k)
    documents = results.get("documents", [[]])[0]
    return "\n\n".join(documents)

async def generate_rag_stream(question: str, context: str):
    prompt = f"""Answer the question strictly using the provided context. 
If the answer is not in the context, say you do not have enough information.

Context:
{context}

Question: {question}
"""
    response = client.models.generate_content_stream(
        model="gemini-2.5-flash",
        contents=prompt
    )
    for chunk in response:
        if chunk.text:
            yield chunk.text

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    context = retrieve_context(request.question, request.top_k)
    
    return StreamingResponse(
        generate_rag_stream(request.question, context),
        media_type="text/plain"
    )
