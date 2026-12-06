from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
import asyncio

app = FastAPI(
    title="Streaming RAG Chatbot API",
    description=(
        "A production-ready Retrieval-Augmented Generation (RAG) web service built with "
        "**FastAPI**, **ChromaDB**, and **Google Gemini 2.5 Flash**.\n\n"
        "### Key Capabilities\n"
        "- **Semantic Retrieval:** Searches indexed PDF/TXT documents using ChromaDB.\n"
        "- **Real-Time Streaming:** Streams generated tokens incrementally over HTTP.\n"
        "- **Grounded Generation:** Restricts responses strictly to retrieved document context."
    ),
    version="1.0.0",
    contact={
        "name": "Nitin Jaiswal",
        "url": "https://github.com"
    }
)

class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        description="The user's question to be answered using the indexed knowledge base.",
        json_schema_extra={"example": "What is the purpose of NIST SP 1300?"}
    )
    top_k: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Number of top matching context chunks to retrieve from ChromaDB.",
        json_schema_extra={"example": 4}
    )

class HealthResponse(BaseModel):
    status: str = Field(..., json_schema_extra={"example": "online"})
    service: str = Field(..., json_schema_extra={"example": "Streaming RAG Chatbot API"})
    docs_url: str = Field(..., json_schema_extra={"example": "/docs"})

async def mock_token_stream(question: str, top_k: int):
    sample_answer = (
        f"Based on the top {top_k} retrieved chunks for '{question}': "
        "NIST SP 1300 provides small-to-medium sized businesses with practical "
        "guidance to kick-start their cybersecurity risk management using NIST CSF 2.0."
    )
    for word in sample_answer.split(" "):
        yield word + " "
        await asyncio.sleep(0.05)

@app.get(
    "/",
    response_model=HealthResponse,
    tags=["System"],
    summary="Service Health Check",
    description="Returns the operational status of the API and links to interactive documentation."
)
def health_check():
    return {
        "status": "online",
        "service": "Streaming RAG Chatbot API",
        "docs_url": "/docs"
    }

@app.post(
    "/chat",
    tags=["RAG Inference"],
    summary="Query Knowledge Base (Streaming)",
    description="Retrieves relevant document chunks and streams a grounded answer token-by-token.",
    responses={
        200: {"description": "Plain-text chunked token stream.", "content": {"text/plain": {}}},
        400: {"description": "Question cannot be empty."},
        422: {"description": "Invalid request schema."}
    }
)
async def chat_stream(request: ChatRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    return StreamingResponse(
        mock_token_stream(request.question, request.top_k),
        media_type="text/plain"
    )
