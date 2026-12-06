from fastapi import FastAPI
from pydantic import BaseModel
from detector import client, ensure_indexed, retrieve_sources, verify_output

app = FastAPI(title="RAG Hallucination Detection API")

@app.on_event("startup")
def startup_event():
    ensure_indexed()

class QueryRequest(BaseModel):
    question: str
    top_k: int = 4

class CustomVerifyRequest(BaseModel):
    question: str
    llm_output: str
    top_k: int = 4

@app.post("/ask-and-verify")
def ask_and_verify(req: QueryRequest):
    sources = retrieve_sources(req.question, req.top_k)
    context = "\n\n".join(sources)

    prompt = f"Answer clearly using only the context below.\nContext:\n{context}\n\nQuestion: {req.question}"
    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    answer = response.text

    verification = verify_output(answer, sources)
    return {
        "question": req.question,
        "llm_answer": answer,
        "verification_report": verification
    }

@app.post("/verify-custom")
def verify_custom_output(req: CustomVerifyRequest):
    sources = retrieve_sources(req.question, req.top_k)
    verification = verify_output(req.llm_output, sources)
    return {
        "question": req.question,
        "tested_output": req.llm_output,
        "verification_report": verification
    }
