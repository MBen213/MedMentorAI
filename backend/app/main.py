
import json
import uuid
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.app.services.pdf_service import extract_pdf_pages
from backend.app.services.tutor_service import answer_question
from backend.app.services.quiz_service import generate_quiz


BASE_DIR = Path(__file__).resolve().parents[2]
LECTURES_DIR = BASE_DIR / "data" / "lectures"
LECTURES_DIR.mkdir(parents=True, exist_ok=True)


app = FastAPI(
    title="MedMentor AI",
    description="Multilingual AI Medical Learning Agent",
    version="0.2.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QuestionRequest(BaseModel):
    lecture_id: str
    question: str
    language: str = "English"


class QuizRequest(BaseModel):
    lecture_id: str
    num_questions: int = Field(default=5, ge=1, le=10)
    difficulty: Literal["Easy", "Medium", "Hard"] = "Medium"
    language: Literal["Arabic", "French", "English"] = "English"


@app.get("/")
def home():
    return {
        "project": "MedMentor AI",
        "status": "running",
        "version": "0.2.0"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/api/lectures/upload")
async def upload_lecture(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported.")

    content = await file.read()

    if not content.startswith(b"%PDF"):
        raise HTTPException(400, "Invalid PDF file.")

    if len(content) > 20 * 1024 * 1024:
        raise HTTPException(413, "Maximum PDF size is 20 MB.")

    lecture_id = str(uuid.uuid4())
    pdf_path = LECTURES_DIR / f"{lecture_id}.pdf"
    json_path = LECTURES_DIR / f"{lecture_id}.json"

    try:
        pdf_path.write_bytes(content)
        pages = extract_pdf_pages(str(pdf_path))

        if not pages:
            raise ValueError("No extractable text found in this PDF.")

        metadata = {
            "lecture_id": lecture_id,
            "filename": Path(file.filename).name,
            "total_pages": len(pages),
            "pages": pages
        }

        json_path.write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

        return {
            "lecture_id": lecture_id,
            "filename": metadata["filename"],
            "total_pages": len(pages),
            "message": "Lecture uploaded and processed successfully."
        }

    except Exception as exc:
        pdf_path.unlink(missing_ok=True)
        json_path.unlink(missing_ok=True)

        raise HTTPException(500, f"PDF processing failed: {exc}")


@app.get("/api/lectures")
def list_lectures():
    lectures = []

    for json_path in LECTURES_DIR.glob("*.json"):
        try:
            metadata = json.loads(
                json_path.read_text(encoding="utf-8")
            )

            lecture_id = metadata.get("lecture_id")
            filename = metadata.get("filename")
            total_pages = metadata.get("total_pages")

            if not lecture_id or not filename:
                continue

            lectures.append({
                "lecture_id": lecture_id,
                "filename": filename,
                "total_pages": total_pages or 0,
                "_modified": json_path.stat().st_mtime
            })

        except (OSError, json.JSONDecodeError, TypeError):
            continue

    lectures.sort(
        key=lambda lecture: lecture["_modified"],
        reverse=True
    )

    for lecture in lectures:
        lecture.pop("_modified")

    return {"lectures": lectures}

@app.post("/api/tutor/ask")
def ask_tutor(request: QuestionRequest):
    if not request.question.strip():
        raise HTTPException(400, "Question cannot be empty.")

    json_path = LECTURES_DIR / f"{request.lecture_id}.json"

    if not json_path.exists():
        raise HTTPException(404, "Lecture not found.")

    try:
        lecture = json.loads(json_path.read_text(encoding="utf-8"))

        result = answer_question(
            request.question,
            lecture["pages"],
            request.language
        )

        return {
            "lecture_id": request.lecture_id,
            **result
        }

    except Exception as exc:
        raise HTTPException(500, f"Tutor error: {exc}")


@app.post("/api/quiz/generate")
def create_quiz(request: QuizRequest):
    json_path = LECTURES_DIR / f"{request.lecture_id}.json"

    if not json_path.exists():
        raise HTTPException(404, "Lecture not found.")

    try:
        lecture = json.loads(
            json_path.read_text(encoding="utf-8")
        )

        result = generate_quiz(
            pages=lecture["pages"],
            num_questions=request.num_questions,
            difficulty=request.difficulty,
            language=request.language,
        )

        return {
            "lecture_id": request.lecture_id,
            "lecture_filename": lecture["filename"],
            **result
        }

    except ValueError as exc:
        raise HTTPException(422, f"Quiz generation failed: {exc}")

    except Exception as exc:
        raise HTTPException(500, f"Quiz generation failed: {exc}")
