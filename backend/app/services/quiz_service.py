
import json
import os
from google import genai


MODEL_NAME = "gemini-3.5-flash-lite"


def generate_quiz(
    pages: list[dict],
    num_questions: int = 5,
    difficulty: str = "Medium",
    language: str = "English",
) -> dict:

    if not os.environ.get("GEMINI_API_KEY"):
        raise RuntimeError("GEMINI_API_KEY is not configured")

    if not pages:
        raise ValueError("The lecture contains no readable pages.")

    valid_page_numbers = {
        item["page"]
        for item in pages
        if isinstance(item.get("page"), int)
    }

    context = "\n\n".join(
        f"[PAGE {item['page']}]\n{item['text']}"
        for item in pages
        if item.get("text", "").strip()
    )

    if not context.strip():
        raise ValueError("The lecture contains no readable text.")

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

    prompt = f"""
You are MedMentor AI, a medical education quiz generator.

TASK:
Generate exactly {num_questions} multiple-choice questions
based strictly on the supplied lecture.

REQUIREMENTS:
- Respond in {language}.
- Difficulty: {difficulty}.
- Every question must have exactly four options.
- Only one option must be correct.
- The explanation must explain why the correct answer is right.
- Questions must test meaningful understanding, not trivial wording.
- Do not introduce facts absent from the lecture.
- Every question must reference the page supporting its answer.
- The source_page must be an actual page number from the supplied lecture.
- Do not invent page references.
- Do not provide diagnosis or treatment advice.
- These questions reflect the lecture content and are not independently
  medically validated.

OUTPUT:
Return valid JSON only, with this exact structure:

{{
  "questions": [
    {{
      "question": "Question text",
      "options": [
        "Option A",
        "Option B",
        "Option C",
        "Option D"
      ],
      "correct_option": 0,
      "explanation": "Explanation",
      "source_page": 1,
      "difficulty": "{difficulty}"
    }}
  ]
}}

correct_option must be an integer from 0 to 3.

LECTURE:
{context}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    raw_text = response.text or ""

    try:
        result = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Gemini returned invalid JSON: {exc}"
        ) from exc

    questions = result.get("questions")

    if not isinstance(questions, list) or not questions:
        raise ValueError("No valid questions were generated.")

    if len(questions) > num_questions:
        raise ValueError("Gemini generated more questions than requested.")

    validated_questions = []

    for index, item in enumerate(questions):
        if not isinstance(item, dict):
            raise ValueError(f"Question {index + 1} is invalid.")

        question = item.get("question")
        options = item.get("options")
        correct_option = item.get("correct_option")
        explanation = item.get("explanation")
        source_page = item.get("source_page")

        if not isinstance(question, str) or not question.strip():
            raise ValueError(f"Question {index + 1} has no text.")

        if (
            not isinstance(options, list)
            or len(options) != 4
            or not all(
                isinstance(option, str) and option.strip()
                for option in options
            )
        ):
            raise ValueError(
                f"Question {index + 1} must have four valid options."
            )

        if (
            not isinstance(correct_option, int)
            or isinstance(correct_option, bool)
            or correct_option not in range(4)
        ):
            raise ValueError(
                f"Question {index + 1} has an invalid correct_option."
            )

        if not isinstance(explanation, str) or not explanation.strip():
            raise ValueError(
                f"Question {index + 1} has no explanation."
            )

        if (
            not isinstance(source_page, int)
            or isinstance(source_page, bool)
            or source_page not in valid_page_numbers
        ):
            raise ValueError(
                f"Question {index + 1} has an invalid source page."
            )

        validated_questions.append({
            "question": question.strip(),
            "options": [option.strip() for option in options],
            "correct_option": correct_option,
            "explanation": explanation.strip(),
            "source_page": source_page,
            "difficulty": difficulty,
        })

    return {
        "questions": validated_questions,
        "total_questions": len(validated_questions),
        "language": language,
        "difficulty": difficulty,
    }
