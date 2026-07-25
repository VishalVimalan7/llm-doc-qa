from dotenv import load_dotenv
import os

load_dotenv()
from fastapi import UploadFile, File
from PyPDF2 import PdfReader
from groq import Groq
from models import Document
from auth import get_current_user
import io
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import SessionLocal
from models import User
from auth import hash_password, verify_password, create_access_token

app = FastAPI()
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# This gives each request a fresh database connection, then closes it
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Defines what data signup/login expect to receive
class SignupRequest(BaseModel):
    email: str
    password: str
    role: str = "member"

class LoginRequest(BaseModel):
    email: str
    password: str

@app.post("/signup")
def signup(request: SignupRequest, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == request.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = User(
        email=request.email,
        hashed_password=hash_password(request.password),
        role=request.role
    )
    db.add(new_user)
    db.commit()
    return {"message": "Signup successful"}

@app.post("/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email).first()
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": user.email, "role": user.role})
    return {"access_token": token, "role": user.role}
@app.post("/upload")
def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db), user=Depends(get_current_user)):
    reader = PdfReader(io.BytesIO(file.file.read()))
    text = ""
    for page in reader.pages:
        text += page.extract_text()

    from models import User
    db_user = db.query(User).filter(User.email == user["email"]).first()

    new_doc = Document(filename=file.filename, content=text, owner_id=db_user.id)
    db.add(new_doc)
    db.commit()
    db.refresh(new_doc)
    return {"message": "Uploaded successfully", "document_id": new_doc.id}


class QuestionRequest(BaseModel):
    document_id: int
    question: str

@app.post("/ask")
def ask_question(request: QuestionRequest, db: Session = Depends(get_db), user=Depends(get_current_user)):
    from models import User
    db_user = db.query(User).filter(User.email == user["email"]).first()

    doc = db.query(Document).filter(Document.id == request.document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # RBAC: only owner or admin can access this document
    if db_user.role != "admin" and doc.owner_id != db_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this document")

    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{
            "role": "user",
            "content": f"Document:\n{doc.content[:8000]}\n\nQuestion: {request.question}"
        }]
    )
    return {"answer": response.choices[0].message.content}