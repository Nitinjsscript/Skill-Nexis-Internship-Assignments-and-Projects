import os
import shutil
from datetime import datetime, timedelta, timezone
from contextlib import asynccontextmanager
import jwt
from passlib.context import CryptContext
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from database import init_db, create_user, get_user, get_analytics
from guardrails import check_input_safety
from rag_service import ensure_sample_loaded, index_pdf_or_txt, stream_multimodal_rag

SECRET_KEY = os.getenv("SECRET_KEY", "nexis-super-secret-jwt-key-2026")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    ensure_sample_loaded()
    yield

app = FastAPI(title="NEXIS GenAI Production Platform", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")

class AuthRequest(BaseModel):
    username: str
    password: str

def create_token(username: str) -> str:
    payload = {"sub": username, "exp": datetime.now(timezone.utc) + timedelta(hours=12)}
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

def get_current_user(creds: HTTPAuthorizationCredentials = Depends(security)) -> str:
    try:
        payload = jwt.decode(creds.credentials, SECRET_KEY, algorithms=["HS256"])
        return payload["sub"]
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired session token.")

@app.get("/")
def serve_ui():
    return FileResponse("static/index.html")

@app.post("/auth/register")
def register(req: AuthRequest):
    if len(req.username.strip()) < 3 or len(req.password) < 4:
        raise HTTPException(status_code=400, detail="Username (3+ chars) and password (4+ chars) required.")
    hashed = pwd_context.hash(req.password)
    if not create_user(req.username.strip(), hashed):
        raise HTTPException(status_code=400, detail="Username already exists.")
    return {"token": create_token(req.username.strip()), "username": req.username.strip()}

@app.post("/auth/login")
def login(req: AuthRequest):
    user = get_user(req.username.strip())
    if not user or not pwd_context.verify(req.password, user[2]):
        raise HTTPException(status_code=401, detail="Invalid username or password.")
    return {"token": create_token(user[1]), "username": user[1]}

@app.post("/documents/upload")
async def upload_doc(file: UploadFile = File(...), username: str = Depends(get_current_user)):
    if not file.filename.lower().endswith((".pdf", ".txt", ".md")):
        raise HTTPException(status_code=400, detail="Only PDF, TXT, and MD files are supported.")
    os.makedirs("uploaded_docs", exist_ok=True)
    save_path = os.path.join("uploaded_docs", file.filename)
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    chunks = index_pdf_or_txt(save_path)
    return {"message": f"Indexed '{file.filename}' ({chunks} chunks)"}

@app.post("/chat/stream")
async def chat_stream(
    question: str = Form(...),
    image: UploadFile | None = File(None),
    username: str = Depends(get_current_user)
):
    is_safe, reason = check_input_safety(question)
    if not is_safe:
        raise HTTPException(status_code=400, detail=reason)

    img_bytes = None
    if image and image.filename:
        if not image.filename.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            raise HTTPException(status_code=400, detail="Image must be PNG, JPG, or WEBP.")
        img_bytes = await image.read()

    return StreamingResponse(
        stream_multimodal_rag(username, question, img_bytes),
        media_type="text/plain"
    )

@app.get("/analytics")
def analytics(username: str = Depends(get_current_user)):
    return get_analytics(username)
