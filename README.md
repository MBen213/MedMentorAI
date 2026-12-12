

\# MedMentor AI



\*\*Your AI-Powered Medical Learning Companion\*\*



MedMentor AI is a multilingual medical education platform designed to help medical students understand lecture materials, practice their knowledge, and organize their revision.



The platform transforms university lecture PDFs into source-grounded explanations and interactive multiple-choice quizzes.



Starting with the Algerian medical education context, MedMentor AI aims to make medical learning more accessible through Arabic, French, and English support.



\## Problem Statement



Medical students often work with lengthy lecture documents and face challenges such as:



\- Understanding complex medical concepts.

\- Finding relevant information in lecture materials.

\- Practicing effectively before examinations.

\- Identifying knowledge gaps and topics requiring revision.



MedMentor AI addresses these challenges through an integrated AI-powered learning workflow.



\## Key Features



\### 1. Lecture Processing

\- Upload PDF lecture documents.

\- Extract readable text page by page.

\- Store processed lecture data locally.

\- Browse previously uploaded lectures.

\- Maximum upload size: 20 MB.



\### 2. AI Medical Tutor

\- Ask questions about uploaded lectures.

\- Generate explanations grounded in retrieved lecture excerpts.

\- Include source-page references.

\- Support Arabic, French, and English responses.

\- Indicate when relevant information cannot be found in the lecture.



\### 3. Interactive MCQ Generation

\- Generate multiple-choice questions from lecture content.

\- Choose Easy, Medium, or Hard difficulty.

\- Select Arabic, French, or English.

\- Receive four answer options per question.

\- Review correct answers, explanations, and source pages.



\### 4. Learning Insights

\- Review quiz performance.

\- Identify strengths and topics requiring improvement.

\- Receive personalized revision suggestions.



\### 5. Multilingual Interface

\- Arabic

\- French

\- English



\## Technology Stack



| Component | Technology |

|---|---|

| Frontend | React 19, TypeScript |

| Build Tool | Vite |

| Styling | Tailwind CSS |

| Icons | Lucide React |

| Backend | Python, FastAPI |

| AI Integration | Google Gemini API |

| PDF Processing | PyMuPDF |

| Data Validation | Pydantic |

| Testing | Pytest |



\## Architecture



```text

MedMentor AI

│

├── frontend/

│   ├── React + TypeScript

│   ├── Multilingual interface

│   └── Learning dashboard

│

├── backend/

│   └── app/

│       ├── main.py

│       └── services/

│           ├── pdf\_service.py

│           ├── tutor\_service.py

│           └── quiz\_service.py

│

├── tests/

│   ├── test\_api.py

│   ├── test\_pdf\_service.py

│   ├── test\_quiz\_service.py

│   └── test\_tutor\_service.py

│

├── data/

│   └── lectures/

│

├── requirements.txt

├── .env.example

└── README.md

```



\## How It Works



1\. A student uploads a medical lecture in PDF format.

2\. The backend extracts readable text and preserves page references.

3\. The student selects a lecture and asks the AI Tutor a question.

4\. The tutor retrieves relevant lecture pages and generates an explanation using Gemini.

5\. The student generates MCQs based on the lecture.

6\. Quiz results are used by the frontend to present learning insights and revision suggestions.



\## Getting Started



\### Prerequisites



\- Python 3.13+

\- Node.js 24+

\- npm

\- Google Gemini API key



\### 1. Clone the Repository



```bash

git clone <YOUR\_GITHUB\_REPOSITORY\_URL>

cd MedMentorAI

```



\### 2. Set Up the Backend



Create and activate a virtual environment:



```powershell

python -m venv .venv

.\\.venv\\Scripts\\Activate.ps1

```



Install dependencies:



```powershell

pip install -r requirements.txt

```



\### 3. Configure Environment Variables



Create your local `.env` file:



```powershell

Copy-Item .env.example .env

```



Add your Gemini API key to `.env`:



```dotenv

GEMINI\_API\_KEY=your\_actual\_api\_key

```



Do not commit `.env` or expose your API key.



\### 4. Start the Backend



Load environment variables into the current PowerShell session:



```powershell

$env:GEMINI\_API\_KEY = "your\_actual\_api\_key"

```



Start FastAPI:



```powershell

python -m uvicorn backend.app.main:app --reload

```



Backend URL:



http://127.0.0.1:8000



API documentation:



http://127.0.0.1:8000/docs



Health check:



http://127.0.0.1:8000/health



\### 5. Start the Frontend



Open another PowerShell terminal:



```powershell

cd frontend

npm install

npm run dev

```



Open:



http://localhost:5173



\## Automated Tests



Run backend tests from the project root:



```powershell

python -m pytest -v

```



The current automated test suite contains \*\*22 passing tests\*\* covering:



\- API endpoints.

\- PDF text extraction.

\- Tutor page retrieval.

\- Quiz generation and validation.



AI service tests use mocks where appropriate to avoid depending on live Gemini responses.



\## Current API Endpoints



| Method | Endpoint | Description |

|---|---|---|

| GET | `/` | API information |

| GET | `/health` | Health check |

| POST | `/api/lectures/upload` | Upload and process a PDF |

| GET | `/api/lectures` | List uploaded lectures |

| POST | `/api/tutor/ask` | Ask the AI Tutor |

| POST | `/api/quiz/generate` | Generate a quiz |



\## Current Limitations



\- PDF processing currently extracts selectable text; scanned PDFs requiring OCR are not supported by the current extraction pipeline.

\- Tutor retrieval uses lexical keyword matching rather than vector-based semantic retrieval.

\- Lecture data is stored locally as PDF and JSON files.

\- Quiz quality depends on the source material and AI-generated output.

\- Performance insights are derived from frontend quiz results and are not a validated medical assessment.

\- The application has not been independently validated for clinical use.



\## Responsible Use



MedMentor AI is an educational tool designed to support medical students.



It is not a medical device and must not be used for patient diagnosis, treatment decisions, or clinical advice.



AI-generated explanations and quizzes should be checked against reliable medical references and course materials.



\## Project Vision



Our vision is to build a reliable multilingual AI learning companion that supports medical students in Algeria and can eventually expand to medical education communities internationally.



\---



\*\*Built for Agent Stack 48 — AI Agents \& Tools Hackathon, December 2026.\*\*



