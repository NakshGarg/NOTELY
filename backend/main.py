import json
import os
import shutil
import uuid
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from gemini_summarizer import generate_important_questions
from gemini_summarizer import generate_important_questions_from_pdf
from gemini_summarizer import generate_mcq_quiz
from gemini_summarizer import generate_mcq_quiz_from_pdf
from gemini_summarizer import generate_story_explanation
from gemini_summarizer import generate_story_explanation_from_pdf
from gemini_summarizer import generate_summary
from gemini_summarizer import generate_summary_from_pdf


load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR.parent / "frontend"
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = DATA_DIR / "uploads"
DATA_FILE = DATA_DIR / "storage.json"


class TextRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Plain text notes to process")


class FeatureResponse(BaseModel):
    success: bool
    feature: str
    result: str


class SignupRequest(BaseModel):
    role: str
    name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=3)
    password: str = Field(..., min_length=1)
    roll_no: str | None = None
    semester: str | None = None
    course: str | None = None


class LoginRequest(BaseModel):
    role: str
    email: str = Field(..., min_length=3)
    password: str = Field(..., min_length=1)


DEFAULT_DATA = {
    "users": [
        {
            "id": 1,
            "role": "teacher",
            "name": "Demo Teacher",
            "email": "teacher@example.com",
            "password": "123456",
            "roll_no": None,
            "semester": None,
            "course": None,
        },
        {
            "id": 2,
            "role": "student",
            "name": "Demo Student",
            "email": "student@example.com",
            "password": "123456",
            "roll_no": "2026CSE014",
            "semester": "Semester 4",
            "course": "B.Tech CSE",
        },
    ],
    "notes": [
        {
            "id": "seed-1",
            "title": "Operating Systems Revision",
            "subject": "Operating Systems",
            "course": "B.Tech CSE",
            "semester": "Semester 4",
            "faculty": "Demo Teacher",
            "teacher_email": "teacher@example.com",
            "text": "Process scheduling, deadlocks, memory management, and quick theory notes for revision week.",
            "pdf_filename": None,
            "pdf_original_name": None,
        }
    ],
    "next_user_id": 3,
}


app = FastAPI(
    title="Notely Backend",
    description="Simple FastAPI backend for note summarization and learning helpers.",
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


DATA_DIR.mkdir(exist_ok=True)
UPLOADS_DIR.mkdir(exist_ok=True)


def ensure_storage_file() -> None:
    if DATA_FILE.exists():
        return

    DATA_FILE.write_text(json.dumps(DEFAULT_DATA, indent=2), encoding="utf-8")


def read_storage() -> dict[str, Any]:
    ensure_storage_file()
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def write_storage(storage: dict[str, Any]) -> None:
    DATA_FILE.write_text(json.dumps(storage, indent=2), encoding="utf-8")


def clean_role(role: str) -> str:
    role = role.strip().lower()
    if role not in {"student", "teacher"}:
        raise HTTPException(status_code=400, detail="Role must be either student or teacher.")
    return role


def clean_email(email: str) -> str:
    email = email.strip().lower()
    if not email:
        raise HTTPException(status_code=400, detail="Email is required.")
    return email


def clean_text(text: str) -> str:
    text = text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text input cannot be empty.")
    return text


def require_api_key() -> None:
    if os.getenv("GEMINI_API_KEY"):
        return

    raise HTTPException(
        status_code=500,
        detail="GEMINI_API_KEY is missing. Add it to your .env file before calling this API.",
    )


def public_user(user: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": user["id"],
        "role": user["role"],
        "name": user["name"],
        "email": user["email"],
        "roll_no": user.get("roll_no"),
        "semester": user.get("semester"),
        "course": user.get("course"),
    }


def public_note(note: dict[str, Any]) -> dict[str, Any]:
    pdf_filename = note.get("pdf_filename")

    return {
        "id": note["id"],
        "title": note["title"],
        "subject": note["subject"],
        "course": note["course"],
        "semester": note["semester"],
        "faculty": note["faculty"],
        "teacher_email": note["teacher_email"],
        "text": note["text"],
        "pdf_filename": pdf_filename,
        "pdf_original_name": note.get("pdf_original_name"),
        "pdf_url": f"/uploads/{pdf_filename}" if pdf_filename else None,
    }


def build_note_text(text: str, file: UploadFile | None) -> str:
    text = text.strip()

    if text:
        return text

    if file and file.filename:
        return (
            f'PDF note "{file.filename}" uploaded successfully. '
            "Open this note and use the AI tools to analyze the attached PDF."
        )

    raise HTTPException(status_code=400, detail="Provide note text or upload a PDF.")


async def read_pdf(file: UploadFile) -> bytes:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded PDF is empty.")

    return content


def handle_ai_error(message: str, error: Exception) -> HTTPException:
    return HTTPException(status_code=500, detail=f"{message}: {error}")


@app.get("/")
def read_root():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/style.css")
def serve_styles():
    return FileResponse(FRONTEND_DIR / "style.css", media_type="text/css")


@app.get("/script.js")
def serve_script():
    return FileResponse(FRONTEND_DIR / "script.js", media_type="application/javascript")


@app.get("/uploads/{filename}")
def serve_uploaded_file(filename: str):
    file_path = UPLOADS_DIR / filename

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Uploaded file not found.")

    return FileResponse(file_path)


@app.get("/health")
def health_check():
    return {"success": True, "status": "ok"}


@app.get("/api")
def api_info():
    return {
        "success": True,
        "message": "Notely FastAPI backend is running.",
        "docs": "/docs",
        "supports_pdf": True,
    }


@app.post("/api/auth/signup")
def signup(payload: SignupRequest):
    storage = read_storage()
    role = clean_role(payload.role)
    email = clean_email(payload.email)

    if any(user["email"] == email for user in storage["users"]):
        raise HTTPException(status_code=400, detail="Email already registered.")

    if role == "student":
        roll_no = (payload.roll_no or "").strip()
        semester = (payload.semester or "").strip()
        course = (payload.course or "").strip()

        if not roll_no or not semester or not course:
            raise HTTPException(
                status_code=400,
                detail="Student signup requires roll number, semester, and course.",
            )
    else:
        roll_no = None
        semester = None
        course = (payload.course or "Faculty Workspace").strip()

    user = {
        "id": storage["next_user_id"],
        "role": role,
        "name": payload.name.strip(),
        "email": email,
        "password": payload.password,
        "roll_no": roll_no,
        "semester": semester,
        "course": course,
    }

    storage["users"].append(user)
    storage["next_user_id"] += 1
    write_storage(storage)

    return {"success": True, "user": public_user(user)}


@app.post("/api/auth/login")
def login(payload: LoginRequest):
    storage = read_storage()
    role = clean_role(payload.role)
    email = clean_email(payload.email)

    user = next((item for item in storage["users"] if item["email"] == email), None)

    if not user or user["password"] != payload.password or user["role"] != role:
        raise HTTPException(status_code=401, detail="Invalid credentials for the selected role.")

    return {"success": True, "user": public_user(user)}


@app.get("/api/notes")
def get_notes(role: str, semester: str | None = None):
    storage = read_storage()
    role = clean_role(role)
    notes = [public_note(note) for note in storage["notes"]]

    if role == "student":
        requested_semester = (semester or "").strip().lower()
        if requested_semester:
            notes = [note for note in notes if note["semester"].strip().lower() == requested_semester]

    notes.sort(key=lambda item: item["id"], reverse=True)
    return {"success": True, "notes": notes}


@app.post("/api/notes/upload")
async def upload_note(
    teacher_email: str = Form(...),
    title: str = Form(...),
    subject: str = Form(...),
    course: str = Form(...),
    semester: str = Form(...),
    faculty: str = Form(...),
    text: str = Form(""),
    file: UploadFile | None = File(None),
):
    storage = read_storage()
    teacher_email = clean_email(teacher_email)
    teacher = next((user for user in storage["users"] if user["email"] == teacher_email), None)

    if not teacher or teacher["role"] != "teacher":
        raise HTTPException(status_code=403, detail="Only registered teachers can upload notes.")

    note_text = build_note_text(text, file)
    saved_pdf_name = None
    original_pdf_name = None

    if file and file.filename:
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF files are supported.")

        original_pdf_name = Path(file.filename).name
        saved_pdf_name = f"{uuid.uuid4().hex}.pdf"
        destination = UPLOADS_DIR / saved_pdf_name

        with destination.open("wb") as output_file:
            shutil.copyfileobj(file.file, output_file)

    note = {
        "id": f"note-{uuid.uuid4().hex[:12]}",
        "title": title.strip(),
        "subject": subject.strip(),
        "course": course.strip(),
        "semester": semester.strip(),
        "faculty": faculty.strip(),
        "teacher_email": teacher_email,
        "text": note_text,
        "pdf_filename": saved_pdf_name,
        "pdf_original_name": original_pdf_name,
    }

    storage["notes"].append(note)
    write_storage(storage)

    return {"success": True, "note": public_note(note)}


@app.post("/api/summarize", response_model=FeatureResponse)
def summarize_notes(payload: TextRequest):
    require_api_key()
    text = clean_text(payload.text)

    try:
        result = generate_summary(text)
    except Exception as error:
        raise handle_ai_error("Failed to summarize notes", error) from error

    return {"success": True, "feature": "summary", "result": result}


@app.post("/api/story-explanation", response_model=FeatureResponse)
def story_explanation(payload: TextRequest):
    require_api_key()
    text = clean_text(payload.text)

    try:
        result = generate_story_explanation(text)
    except Exception as error:
        raise handle_ai_error("Failed to generate story explanation", error) from error

    return {"success": True, "feature": "story_explanation", "result": result}


@app.post("/api/important-questions", response_model=FeatureResponse)
def important_questions(payload: TextRequest):
    require_api_key()
    text = clean_text(payload.text)

    try:
        result = generate_important_questions(text)
    except Exception as error:
        raise handle_ai_error("Failed to generate important questions", error) from error

    return {"success": True, "feature": "important_questions", "result": result}


@app.post("/api/quiz", response_model=FeatureResponse)
def quiz_questions(payload: TextRequest):
    require_api_key()
    text = clean_text(payload.text)

    try:
        result = generate_mcq_quiz(text)
    except Exception as error:
        raise handle_ai_error("Failed to generate quiz", error) from error

    return {"success": True, "feature": "quiz", "result": result}


@app.post("/api/pdf/summarize", response_model=FeatureResponse)
async def summarize_pdf(file: UploadFile = File(...)):
    require_api_key()
    pdf_bytes = await read_pdf(file)

    try:
        result = generate_summary_from_pdf(pdf_bytes, file.filename)
    except Exception as error:
        raise handle_ai_error("Failed to summarize PDF", error) from error

    return {"success": True, "feature": "summary", "result": result}


@app.post("/api/pdf/story-explanation", response_model=FeatureResponse)
async def story_explanation_pdf(file: UploadFile = File(...)):
    require_api_key()
    pdf_bytes = await read_pdf(file)

    try:
        result = generate_story_explanation_from_pdf(pdf_bytes, file.filename)
    except Exception as error:
        raise handle_ai_error("Failed to generate story explanation from PDF", error) from error

    return {"success": True, "feature": "story_explanation", "result": result}


@app.post("/api/pdf/important-questions", response_model=FeatureResponse)
async def important_questions_pdf(file: UploadFile = File(...)):
    require_api_key()
    pdf_bytes = await read_pdf(file)

    try:
        result = generate_important_questions_from_pdf(pdf_bytes, file.filename)
    except Exception as error:
        raise handle_ai_error("Failed to generate important questions from PDF", error) from error

    return {"success": True, "feature": "important_questions", "result": result}


@app.post("/api/pdf/quiz", response_model=FeatureResponse)
async def quiz_pdf(file: UploadFile = File(...)):
    require_api_key()
    pdf_bytes = await read_pdf(file)

    try:
        result = generate_mcq_quiz_from_pdf(pdf_bytes, file.filename)
    except Exception as error:
        raise handle_ai_error("Failed to generate quiz from PDF", error) from error

    return {"success": True, "feature": "quiz", "result": result}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
