import os
import re
from google import genai


MODEL_NAME = "gemini-3.5-flash-lite"


def retrieve_pages(question: str, pages: list[dict], limit: int = 4):
    words = set(re.findall(r"\w+", question.lower()))

    scored = []

    for item in pages:
        page_words = set(re.findall(r"\w+", item["text"].lower()))
        score = len(words.intersection(page_words))

        if score > 0:
            scored.append((score, item))

    scored.sort(key=lambda item: item[0], reverse=True)

    return [item for _, item in scored[:limit]]


def answer_question(question: str, pages: list[dict], language: str):
    if not os.environ.get("GEMINI_API_KEY"):
        raise RuntimeError("GEMINI_API_KEY is not configured")

    relevant_pages = retrieve_pages(question, pages)

    if not relevant_pages:
        return {
            "answer": "I could not find relevant information in this lecture.",
            "sources": []
        }

    context = "\n\n".join(
        f"[PAGE {item['page']}]\n{item['text']}"
        for item in relevant_pages
    )

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

    prompt = f"""
You are MedMentor AI, a medical education tutor.

IMPORTANT RULES:
- Answer using ONLY the supplied lecture excerpts.
- Do not invent facts or citations.
- If the excerpts do not contain enough information, say so clearly.
- Cite every important factual statement with its source page, using [Page N].
- Do not provide medical diagnosis or treatment advice.
- Explain concepts at the level of a second-year medical student.
- Respond in this language: {language}.

LECTURE EXCERPTS:
{context}

STUDENT QUESTION:
{question}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return {
        "answer": response.text or "No answer was generated.",
        "sources": [
            {"page": item["page"]}
            for item in relevant_pages
        ]
    }
