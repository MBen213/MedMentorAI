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
