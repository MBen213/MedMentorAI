import pytest
from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["project"] == "MedMentor AI"
    assert response.json()["status"] == "running"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_upload_rejects_non_pdf_file():
    response = client.post(
        "/api/lectures/upload",
        files={"file": ("lecture.txt", b"Some text", "text/plain")}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Only PDF files are supported."


def test_upload_rejects_invalid_pdf():
    response = client.post(
        "/api/lectures/upload",
        files={"file": ("lecture.pdf", b"This is not a PDF", "application/pdf")}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid PDF file."


def test_tutor_rejects_empty_question():
    response = client.post(
        "/api/tutor/ask",
        json={
            "lecture_id": "nonexistent-lecture",
            "question": "   ",
            "language": "English"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Question cannot be empty."


def test_tutor_returns_404_for_missing_lecture():
    response = client.post(
        "/api/tutor/ask",
        json={
            "lecture_id": "nonexistent-lecture",
            "question": "What is depolarization?",
            "language": "English"
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Lecture not found."

import json
import fitz


def test_upload_valid_pdf_succeeds(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "backend.app.main.LECTURES_DIR",
        tmp_path
    )

    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), "Cardiac electrophysiology")
    pdf_bytes = document.tobytes()
    document.close()

    response = client.post(
        "/api/lectures/upload",
        files={
            "file": (
                "cardiac.pdf",
                pdf_bytes,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()
    lecture_id = data["lecture_id"]

    assert data["filename"] == "cardiac.pdf"
    assert data["total_pages"] == 1
    assert (tmp_path / f"{lecture_id}.pdf").exists()
    assert (tmp_path / f"{lecture_id}.json").exists()


def test_list_lectures_returns_saved_lecture(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "backend.app.main.LECTURES_DIR",
        tmp_path
    )

    lecture = {
        "lecture_id": "test-lecture-123",
        "filename": "cardiac.pdf",
        "total_pages": 3,
        "pages": []
    }

    (tmp_path / "test-lecture-123.json").write_text(
        json.dumps(lecture),
        encoding="utf-8"
    )

    response = client.get("/api/lectures")

    assert response.status_code == 200

    lectures = response.json()["lectures"]

    assert len(lectures) == 1
    assert lectures[0]["lecture_id"] == "test-lecture-123"
    assert lectures[0]["filename"] == "cardiac.pdf"


def test_tutor_returns_mocked_answer(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "backend.app.main.LECTURES_DIR",
        tmp_path
    )

    lecture = {
        "lecture_id": "tutor-test-123",
        "filename": "cardiac.pdf",
        "total_pages": 1,
        "pages": [
            {
                "page": 1,
                "text": "Depolarization occurs through sodium influx."
            }
        ]
    }

    (tmp_path / "tutor-test-123.json").write_text(
        json.dumps(lecture),
        encoding="utf-8"
    )

    def fake_answer_question(question, pages, language):
        return {
            "answer": "Depolarization occurs through sodium influx. [Page 1]",
            "sources": [{"page": 1}]
        }

    monkeypatch.setattr(
        "backend.app.main.answer_question",
        fake_answer_question
    )

    response = client.post(
        "/api/tutor/ask",
        json={
            "lecture_id": "tutor-test-123",
            "question": "What causes depolarization?",
            "language": "English"
        }
    )

    assert response.status_code == 200
    assert "[Page 1]" in response.json()["answer"]
    assert response.json()["sources"] == [{"page": 1}]

def test_upload_duplicate_pdf_does_not_create_another_lecture(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(
        "backend.app.main.LECTURES_DIR",
        tmp_path
    )

    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), "Cardiac electrophysiology")
    pdf_bytes = document.tobytes()
    document.close()

    first_response = client.post(
        "/api/lectures/upload",
        files={
            "file": (
                "cardiac.pdf",
                pdf_bytes,
                "application/pdf"
            )
        }
    )

    assert first_response.status_code == 200
    first_data = first_response.json()

    second_response = client.post(
        "/api/lectures/upload",
        files={
            "file": (
                "cardiac_copy.pdf",
                pdf_bytes,
                "application/pdf"
            )
        }
    )

    assert second_response.status_code == 200

    second_data = second_response.json()

    assert second_data["lecture_id"] == first_data["lecture_id"]
    assert second_data["message"] == "Lecture already exists."

    json_files = list(tmp_path.glob("*.json"))
    pdf_files = list(tmp_path.glob("*.pdf"))

    assert len(json_files) == 1
    assert len(pdf_files) == 1

def test_quiz_generation_is_persisted(tmp_path, monkeypatch):
    monkeypatch.setattr("backend.app.main.LECTURES_DIR", tmp_path)
    monkeypatch.setattr(
        "backend.app.main.QUIZ_HISTORY_PATH",
        tmp_path / "quiz_history.json"
    )

    lecture = {
        "lecture_id": "quiz-test-123",
        "filename": "cardiac.pdf",
        "pages": [{"page": 1, "text": "Cardiac electrophysiology"}]
    }

    (tmp_path / "quiz-test-123.json").write_text(
        json.dumps(lecture),
        encoding="utf-8"
    )

    def fake_generate_quiz(pages, num_questions, difficulty, language):
        return {
            "questions": [{"question": "Test question"}] * 3,
            "total_questions": 3,
            "language": language,
            "difficulty": difficulty
        }

    monkeypatch.setattr(
        "backend.app.main.generate_quiz",
        fake_generate_quiz
    )

    response = client.post(
        "/api/quiz/generate",
        json={
            "lecture_id": "quiz-test-123",
            "num_questions": 3,
            "difficulty": "Medium",
            "language": "French"
        }
    )

    assert response.status_code == 200
    assert response.json()["total_questions"] == 3

    history = json.loads(
        (tmp_path / "quiz_history.json").read_text(encoding="utf-8")
    )

    assert len(history["generations"]) == 1
    assert history["generations"][0]["lecture_id"] == "quiz-test-123"
    assert history["generations"][0]["total_questions"] == 3
    assert history["generations"][0]["language"] == "French"


def test_quiz_result_is_saved_and_duplicate_is_ignored(
    tmp_path, monkeypatch
):
    monkeypatch.setattr("backend.app.main.LECTURES_DIR", tmp_path)
    monkeypatch.setattr(
        "backend.app.main.QUIZ_HISTORY_PATH",
        tmp_path / "quiz_history.json"
    )

    lecture = {
        "lecture_id": "result-test-123",
        "filename": "cardiac.pdf",
        "pages": []
    }

    (tmp_path / "result-test-123.json").write_text(
        json.dumps(lecture),
        encoding="utf-8"
    )

    payload = {
        "attempt_id": "attempt-001",
        "lecture_id": "result-test-123",
        "score": 4,
        "total_questions": 5,
        "difficulty": "Medium",
        "language": "French"
    }

    first_response = client.post("/api/quiz/results", json=payload)

    assert first_response.status_code == 200
    assert first_response.json()["already_recorded"] is False
    assert first_response.json()["result"]["percentage"] == 80

    second_response = client.post("/api/quiz/results", json=payload)

    assert second_response.status_code == 200
    assert second_response.json()["already_recorded"] is True

    history = json.loads(
        (tmp_path / "quiz_history.json").read_text(encoding="utf-8")
    )

    assert len(history["attempts"]) == 1

    stats_response = client.get("/api/quiz/stats")

    assert stats_response.status_code == 200
    assert stats_response.json()["completed_attempts"] == 1
    assert stats_response.json()["average_score"] == 80


def test_quiz_stats_returns_zero_when_history_is_empty(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(
        "backend.app.main.QUIZ_HISTORY_PATH",
        tmp_path / "quiz_history.json"
    )

    response = client.get("/api/quiz/stats")

    assert response.status_code == 200
    assert response.json()["quiz_generation_count"] == 0
    assert response.json()["total_questions_generated"] == 0
    assert response.json()["completed_attempts"] == 0
    assert response.json()["average_score"] == 0


def test_quiz_result_rejects_score_above_total_questions(
    tmp_path, monkeypatch
):
    monkeypatch.setattr("backend.app.main.LECTURES_DIR", tmp_path)
    monkeypatch.setattr(
        "backend.app.main.QUIZ_HISTORY_PATH",
        tmp_path / "quiz_history.json"
    )

    lecture = {
        "lecture_id": "invalid-result-123",
        "filename": "cardiac.pdf",
        "pages": []
    }

    (tmp_path / "invalid-result-123.json").write_text(
        json.dumps(lecture),
        encoding="utf-8"
    )

    response = client.post(
        "/api/quiz/results",
        json={
            "attempt_id": "attempt-invalid",
            "lecture_id": "invalid-result-123",
            "score": 6,
            "total_questions": 5,
            "difficulty": "Medium",
            "language": "English"
        }
    )

    assert response.status_code == 422


def test_quiz_result_returns_404_for_missing_lecture(
    tmp_path, monkeypatch
):
    monkeypatch.setattr("backend.app.main.LECTURES_DIR", tmp_path)
    monkeypatch.setattr(
        "backend.app.main.QUIZ_HISTORY_PATH",
        tmp_path / "quiz_history.json"
    )

    response = client.post(
        "/api/quiz/results",
        json={
            "attempt_id": "attempt-missing",
            "lecture_id": "missing-lecture",
            "score": 3,
            "total_questions": 5,
            "difficulty": "Easy",
            "language": "English"
        }
    )

    assert response.status_code == 404

def test_list_lectures_hides_duplicate_pdfs_and_keeps_quiz_link(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(
        "backend.app.main.LECTURES_DIR",
        tmp_path
    )

    import hashlib

    document = fitz.open()
    document.new_page()
    pdf_bytes = document.tobytes()
    document.close()

    pdf_hash = hashlib.sha256(pdf_bytes).hexdigest()

    lecture_ids = [
        "2dc3c701-e960-4ad2-b72a-84a2acd34610",
        "d8bec9be-21d9-43f8-88d6-187d1f2bb768",
        "eb54e4d9-0c3b-46b9-acdc-184af0306d25",
    ]

    for lecture_id in lecture_ids:
        (tmp_path / f"{lecture_id}.pdf").write_bytes(pdf_bytes)

        metadata = {
            "lecture_id": lecture_id,
            "filename": "electrophysiologie_cardiaque.pdf",
            "total_pages": 1,
            "pages": [],
        }

        (tmp_path / f"{lecture_id}.json").write_text(
            json.dumps(metadata),
            encoding="utf-8"
        )

    response = client.get("/api/lectures")

    assert response.status_code == 200

    lectures = response.json()["lectures"]

    assert len(lectures) == 1
    assert lectures[0]["lecture_id"] == (
        "eb54e4d9-0c3b-46b9-acdc-184af0306d25"
    )

    assert len(list(tmp_path.glob("*.json"))) == 3
    assert len(list(tmp_path.glob("*.pdf"))) == 3

