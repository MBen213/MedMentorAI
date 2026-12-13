
import json
import uuid
import hashlib
from datetime import datetime, timezone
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

QUIZ_HISTORY_PATH = BASE_DIR / "data" / "quiz_history.json"


def read_quiz_history():
    """Read persistent quiz statistics and attempts."""
    if not QUIZ_HISTORY_PATH.exists():
        return {"generations": [], "attempts": []}

    try:
        data = json.loads(
            QUIZ_HISTORY_PATH.read_text(encoding="utf-8")
        )

        if not isinstance(data, dict):
            raise ValueError("Invalid quiz history format.")

        data.setdefault("generations", [])
        data.setdefault("attempts", [])

        return data

    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        raise HTTPException(500, "Could not read quiz history.")


def write_quiz_history(data):
    """Write quiz history atomically using a temporary file."""
    temp_path = QUIZ_HISTORY_PATH.with_suffix(".tmp")

    try:
        QUIZ_HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)

        temp_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

        temp_path.replace(QUIZ_HISTORY_PATH)

    except OSError:
        temp_path.unlink(missing_ok=True)
        raise HTTPException(500, "Could not save quiz history.")


def find_existing_lecture(content_hash: str):
    """Find an existing lecture using its SHA-256 hash."""
    for json_path in LECTURES_DIR.glob("*.json"):
        try:
            metadata = json.loads(
                json_path.read_text(encoding="utf-8")
            )

            stored_hash = metadata.get("sha256")

            if stored_hash:
                if stored_hash == content_hash:
                    return metadata
                continue

            # Support older lecture records without a stored hash.
            lecture_id = metadata.get("lecture_id")
            if not lecture_id:
                continue

            pdf_path = LECTURES_DIR / f"{lecture_id}.pdf"

            if not pdf_path.is_file():
                continue

            existing_hash = hashlib.sha256(
                pdf_path.read_bytes()
            ).hexdigest()

            if existing_hash == content_hash:
                return metadata

        except (OSError, json.JSONDecodeError, TypeError):
            continue

    return None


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


class QuizResultRequest(BaseModel):
    attempt_id: str = Field(min_length=1, max_length=100)
    lecture_id: str
    score: int = Field(ge=0)
    total_questions: int = Field(ge=1, le=10)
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

    content_hash = hashlib.sha256(content).hexdigest()

    existing_lecture = find_existing_lecture(content_hash)

    if existing_lecture:
        return {
            "lecture_id": existing_lecture["lecture_id"],
            "filename": existing_lecture["filename"],
            "total_pages": existing_lecture.get("total_pages", 0),
            "message": "Lecture already exists."
        }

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
            "sha256": content_hash,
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
    lectures_by_hash = {}

    history = read_quiz_history()
    quiz_attempt_ids = {
        item.get("lecture_id")
        for item in history["attempts"]
        if item.get("lecture_id")
    }
    quiz_generation_ids = {
        item.get("lecture_id")
        for item in history["generations"]
        if item.get("lecture_id")
    }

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

            pdf_path = LECTURES_DIR / f"{lecture_id}.pdf"

            if pdf_path.is_file():
                content_hash = hashlib.sha256(
                    pdf_path.read_bytes()
                ).hexdigest()
            else:
                content_hash = f"missing-pdf:{lecture_id}"

            candidate = {
                "lecture_id": lecture_id,
                "filename": filename,
                "total_pages": total_pages or 0,
                "_modified": json_path.stat().st_mtime,
                "_quiz_attempt": lecture_id in quiz_attempt_ids,
                "_quiz_generation": lecture_id in quiz_generation_ids,
            }

            current = lectures_by_hash.get(content_hash)

            candidate_priority = (
                candidate["_quiz_attempt"],
                candidate["_quiz_generation"],
                candidate["_modified"],
            )

            if current is None:
                lectures_by_hash[content_hash] = candidate
            else:
                current_priority = (
                    current["_quiz_attempt"],
                    current["_quiz_generation"],
                    current["_modified"],
                )

                if candidate_priority > current_priority:
                    lectures_by_hash[content_hash] = candidate

        except (OSError, json.JSONDecodeError, TypeError):
            continue

    lectures = list(lectures_by_hash.values())
    lectures.sort(
        key=lambda lecture: lecture["_modified"],
        reverse=True
    )

    for lecture in lectures:
        lecture.pop("_modified")
        lecture.pop("_quiz_attempt")
        lecture.pop("_quiz_generation")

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


@app.post("/api/quiz/results")
def save_quiz_result(request: QuizResultRequest):
    if request.score > request.total_questions:
        raise HTTPException(
            422,
            "Score cannot exceed total questions."
        )

    json_path = LECTURES_DIR / f"{request.lecture_id}.json"

    if not json_path.exists():
        raise HTTPException(404, "Lecture not found.")

    try:
        lecture = json.loads(
            json_path.read_text(encoding="utf-8")
        )

        history = read_quiz_history()

        existing_attempt = next(
            (
                attempt for attempt in history["attempts"]
                if attempt.get("attempt_id") == request.attempt_id
            ),
            None
        )

        if existing_attempt:
            return {
                "message": "Attempt already recorded.",
                "already_recorded": True,
                "result": existing_attempt
            }

        percentage = round(
            (request.score / request.total_questions) * 100,
            2
        )

        result = {
            "attempt_id": request.attempt_id,
            "lecture_id": request.lecture_id,
            "lecture_filename": lecture.get("filename", ""),
            "score": request.score,
            "total_questions": request.total_questions,
            "percentage": percentage,
            "difficulty": request.difficulty,
            "language": request.language,
            "completed_at": datetime.now(timezone.utc).isoformat()
        }

        history["attempts"].append(result)
        write_quiz_history(history)

        return {
            "message": "Quiz result saved successfully.",
            "already_recorded": False,
            "result": result
        }

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            500,
            f"Could not save quiz result: {exc}"
        )


@app.get("/api/quiz/stats")
def get_quiz_stats():
    history = read_quiz_history()

    generations = history["generations"]
    attempts = history["attempts"]

    total_questions_generated = sum(
        item.get("total_questions", 0)
        for item in generations
    )

    average_score = (
        round(
            sum(item.get("percentage", 0) for item in attempts)
            / len(attempts),
            2
        )
        if attempts else 0
    )

    return {
        "quiz_generation_count": len(generations),
        "total_questions_generated": total_questions_generated,
        "completed_attempts": len(attempts),
        "average_score": average_score
    }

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

        generation = {
            "generation_id": str(uuid.uuid4()),
            "lecture_id": request.lecture_id,
            "lecture_filename": lecture["filename"],
            "total_questions": result["total_questions"],
            "difficulty": request.difficulty,
            "language": request.language,
            "generated_at": datetime.now(timezone.utc).isoformat()
        }

        try:
            history = read_quiz_history()
            history["generations"].append(generation)
            write_quiz_history(history)
        except Exception as storage_error:
            # Keep successful quiz generation available even if
            # statistics storage temporarily fails.
            print(f"Quiz generation statistics were not saved: {storage_error}")

        return {
            "lecture_id": request.lecture_id,
            "lecture_filename": lecture["filename"],
            **result
        }

    except ValueError as exc:
        raise HTTPException(422, f"Quiz generation failed: {exc}")

    except Exception as exc:
        raise HTTPException(500, f"Quiz generation failed: {exc}")


