import pytest

from backend.app.services.tutor_service import retrieve_pages


@pytest.fixture
def lecture_pages():
    return [
        {
            "page": 1,
            "text": "The cardiac muscle contains specialized cells."
        },
        {
            "page": 2,
            "text": "Action potential depolarization occurs through sodium influx."
        },
        {
            "page": 3,
            "text": "The plateau phase involves calcium channels."
        },
        {
            "page": 4,
            "text": "The cardiac cycle includes systole and diastole."
        },
    ]


import pytest


def test_retrieve_pages_returns_most_relevant_page(lecture_pages):
    results = retrieve_pages(
        "sodium influx depolarization",
        lecture_pages
    )

    assert len(results) > 0
    assert results[0]["page"] == 2


def test_retrieve_pages_respects_limit(lecture_pages):
    results = retrieve_pages(
        "cardiac",
        lecture_pages,
        limit=2
    )

    assert len(results) <= 2


def test_retrieve_pages_returns_empty_for_unrelated_question(lecture_pages):
    results = retrieve_pages(
        "quantum mechanics black holes",
        lecture_pages
    )

    assert results == []


def test_retrieve_pages_orders_results_by_relevance():
    pages = [
        {"page": 1, "text": "Cardiac muscle"},
        {"page": 2, "text": "Cardiac muscle sodium influx depolarization"},
        {"page": 3, "text": "Sodium channels"},
    ]

    results = retrieve_pages(
        "cardiac sodium depolarization",
        pages
    )

    assert results[0]["page"] == 2
