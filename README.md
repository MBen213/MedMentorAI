# MedMentor AI

**Your AI-Powered Medical Learning Companion**

MedMentor AI is a multilingual medical education platform designed to help medical students learn from their university lecture materials, test their knowledge, and identify areas that need further revision.

The platform transforms PDF lectures into AI-assisted explanations and interactive multiple-choice quizzes, with a focus on source-grounded learning.

Initially designed for the Algerian medical education context, MedMentor AI supports Arabic, French, and English learning workflows.

## The Problem

Medical students frequently face challenges when studying lengthy and complex lecture documents:

- Understanding difficult medical concepts.
- Finding relevant information across lecture materials.
- Practicing effectively before examinations.
- Identifying knowledge gaps and weak topics.
- Organizing revision based on learning performance.

MedMentor AI brings these learning activities together in one platform.

## Key Features

### 1. Lecture Management

- Upload medical lecture PDFs.
- Extract text while preserving page references.
- Browse uploaded lectures.
- Detect duplicate PDF uploads.
- Support PDF files up to 20 MB.

### 2. AI Medical Tutor

- Ask questions about uploaded lectures.
- Generate explanations using retrieved lecture excerpts.
- Display source-page references.
- Support Arabic, French, and English learning interactions.
- Indicate when relevant information cannot be found in the available lecture content.

### 3. Interactive MCQ Generation

- Generate quizzes from uploaded lecture materials.
- Choose Easy, Medium, or Hard difficulty.
- Select the quiz language.
- Answer multiple-choice questions.
- Review correct answers, explanations, and source references.

### 4. Learning Insights

- Track quiz generation statistics.
- Save completed quiz attempts.
- Calculate average quiz performance.
- Review completed attempts and learning progress.
- Identify topics that may require additional revision.

Quiz history and statistics are persisted locally by the backend.

### 5. Multilingual Learning Interface

The platform is designed around three languages:

- Arabic
- French
- English

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React 19, TypeScript |
| Build Tool | Vite |
| Styling | Tailwind CSS 4 |
| Icons | Lucide React |
| Backend | Python, FastAPI |
| AI Integration | Google Gemini API |
| PDF Processing | PyMuPDF |
| Data Validation | Pydantic |
| Automated Testing | Pytest |

## Architecture

```text
MedMentor AI/
├── backend/
│   └── app/
│       ├── main.py
│       ├── routers/
│       └── services/
│           ├── pdf_service.py
│           ├── tutor_service.py
│           └── quiz_service.py
├── frontend/
│   ├── public/
│   └── src/
│       ├── App.tsx
│       └── ...
├── tests/
│   ├── test_api.py
│   ├── test_pdf_service.py
│   ├── test_quiz_service.py
│   └── test_tutor_service.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## How It Works

1. A student uploads a medical lecture in PDF format.
2. The backend extracts readable text and preserves page information.
3. The student selects a lecture and asks the AI Tutor a question.
4. The tutor retrieves relevant lecture excerpts and uses Gemini to generate an explanation.
5. The student generates MCQs based on the lecture.
6. Quiz attempts are saved and used to calculate learning statistics.

## Getting Started

### Prerequisites

- Python 3.13 or later
- Node.js 24 or later
- npm
- A Google Gemini API key

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd MedMentorAI
```

### 2. Set Up the Backend

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

### 3. Configure the Gemini API Key

Set the API key in your PowerShell session:

```powershell
$env:GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

Never commit your actual API key or share it publicly.

Alternatively, use `.env.example` as a reference for your local environment configuration.

### 4. Start the Backend

From the project root:

```powershell
python -m uvicorn backend.app.main:app --reload
```

Backend:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

Health check:

`http://127.0.0.1:8000/health`

### 5. Start the Frontend

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the application:

`http://localhost:5173`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | Health check |
| POST | `/api/lectures/upload` | Upload and process a lecture PDF |
| GET | `/api/lectures` | Retrieve uploaded lectures |
| POST | `/api/tutor/ask` | Ask the AI Tutor |
| POST | `/api/quiz/generate` | Generate MCQs |
| POST | `/api/quiz/results` | Save a completed quiz attempt |
| GET | `/api/quiz/stats` | Retrieve quiz statistics |

## Automated Testing

The backend test suite currently contains **29 passing tests**.

Run the tests from the project root:

```powershell
python -m pytest -q
```

Frontend production build:

```powershell
cd frontend
npm run build
```

Frontend lint:

```powershell
npm run lint
```

The automated tests cover API behavior, PDF processing, tutor functionality, quiz generation, and quiz result persistence.

## Current Limitations

- PDF extraction currently supports selectable text; scanned documents requiring OCR are not supported by the current extraction pipeline.
- Tutor retrieval currently relies on lexical keyword matching rather than multilingual vector-based semantic retrieval.
- Cross-language retrieval and response-language consistency require further improvement.
- Lecture files and quiz history are stored locally.
- AI-generated explanations and questions may require verification against course materials and trusted medical references.
- Learning insights are educational indicators, not validated medical assessments.
- The platform has not been independently validated for clinical use.

## Responsible Use

MedMentor AI is an educational support tool for medical students.

It is not a medical device and must not be used for patient diagnosis, treatment decisions, or clinical advice.

Students should verify AI-generated explanations and quiz content against reliable medical references and their official course materials.

## Future Development

Planned improvements include:

- Multilingual semantic retrieval.
- More reliable source-grounded answers.
- Improved language consistency.
- Personalized revision planning.
- Expanded learning analytics.
- Additional AI agent capabilities and educational tools.

## Project Vision

Our vision is to build a reliable multilingual AI learning companion that makes medical education more accessible to students in Algeria and, eventually, internationally.

---

**Built for Agent Stack 48 — AI Agents & Tools Hackathon, December 2026.**