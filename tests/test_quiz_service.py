import json
from unittest.mock import patch

import pytest

from backend.app.services.quiz_service import generate_quiz


@pytest.fixture
def lecture_pages():
    return [
        {
            "page": 1,
            "text": "The cardiac action potential has five phases."
        },
        {
            "page": 2,
            "text": "Phase zero is caused by rapid sodium influx."
        },
    ]


@pytest.fixture
def valid_quiz_response():
    return {
        "questions": [
            {
                "question": "What causes phase zero depolarization?",
                "options": [
                    "Sodium influx",
                    "Potassium influx",
                    "Calcium removal",
                    "Chloride influx"
                ],
                "correct_option": 0,
                "explanation": "Rapid sodium influx causes depolarization.",
                "source_page": 2,
                "difficulty": "Medium"
            }
        ]
    }


def mock_gemini(response_text):
    mock_client = patch(
        "backend.app.services.quiz_service.genai.Client"
    )
    client_class = mock_client.start()

    client = client_class.return_value
    client.models.generate_content.return_value.text = response_text

    return mock_client


def test_generate_quiz_returns_valid_questions(
    lecture_pages,
    valid_quiz_response,
    monkeypatch
):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    mock = mock_gemini(json.dumps(valid_quiz_response))

    try:
        result = generate_quiz(
            pages=lecture_pages,
            num_questions=5,
            difficulty="Medium",
            language="English"
        )
    finally:
        mock.stop()

    assert result["total_questions"] == 1
    assert result["language"] == "English"
    assert result["difficulty"] == "Medium"

    question = result["questions"][0]

    assert len(question["options"]) == 4
    assert question["correct_option"] == 0
    assert question["source_page"] == 2


def test_generate_quiz_rejects_empty_pages(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    with pytest.raises(ValueError, match="no readable pages"):
        generate_quiz(pages=[])


def test_generate_quiz_rejects_pages_without_text(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    with pytest.raises(ValueError, match="no readable text"):
        generate_quiz(pages=[{"page": 1, "text": "   "}])


def test_generate_quiz_rejects_invalid_json(
    lecture_pages,
    monkeypatch
):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    mock = mock_gemini("This is not JSON")

    try:
        with pytest.raises(ValueError, match="invalid JSON"):
            generate_quiz(lecture_pages)
    finally:
        mock.stop()


def test_generate_quiz_rejects_invalid_correct_option(
    lecture_pages,
    valid_quiz_response,
    monkeypatch
):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    invalid = valid_quiz_response.copy()
    invalid["questions"] = [
        valid_quiz_response["questions"][0].copy()
    ]
    invalid["questions"][0]["correct_option"] = 5

    mock = mock_gemini(json.dumps(invalid))

    try:
        with pytest.raises(ValueError, match="invalid correct_option"):
            generate_quiz(lecture_pages)
    finally:
        mock.stop()


def test_generate_quiz_rejects_unknown_source_page(
    lecture_pages,
    valid_quiz_response,
    monkeypatch
):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    invalid = valid_quiz_response.copy()
    invalid["questions"] = [
        valid_quiz_response["questions"][0].copy()
    ]
    invalid["questions"][0]["source_page"] = 99

    mock = mock_gemini(json.dumps(invalid))

    try:
        with pytest.raises(ValueError, match="invalid source page"):
            generate_quiz(lecture_pages)
    finally:
        mock.stop()


def test_generate_quiz_rejects_too_many_questions(
    lecture_pages,
    valid_quiz_response,
    monkeypatch
):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    invalid = {
        "questions": [
            valid_quiz_response["questions"][0],
            valid_quiz_response["questions"][0]
        ]
    }

    mock = mock_gemini(json.dumps(invalid))

    try:
        with pytest.raises(
            ValueError,
            match="more questions than requested"
        ):
            generate_quiz(
                pages=lecture_pages,
                num_questions=1
            )
    finally:
        mock.stop()
