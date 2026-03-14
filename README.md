# Peblo Quiz Engine

Peblo Quiz Engine is an AI-powered backend system designed to ingest educational PDF content, extract and chunk text, and dynamically generate quizzes using the Groq LLM API. It provides an adaptive learning experience by adjusting quiz difficulty based on a student's prior performance.

---

## 🏗 Architecture Overview

The backend is built with **FastAPI** in Python and relies on **SQLite3** for data persistence through **SQLAlchemy ORM**.

There are three primary layers:
1. **API Routers**: Expose endpoints for `/ingest`, `/quiz`, and `/answers`.
2. **Services**: Contain business logic:
    - `pdf_extractor.py`: Uses `pdfplumber` to extract content and split it into ~400-word chunks.
    - `llm_service.py`: Integrates with the **Groq API** (`llama-3.3-70b-versatile`) with strict JSON prompting and automatic fallback retries to generate educational quizzes.
    - `adaptive.py`: Analyzes a student's historical correct-answer rate to dynamically yield an `"easy"`, `"medium"`, or `"hard"` difficulty tier.
3. **Models**: Defines database schemas.

---

## 🛠 Design Decisions

- **Strict JSON LLM Prompting**: Since LLMs often include markdown formatting (e.g., ```json), the extraction logic in `llm_service` forcibly strips these ticks. If JSON parsing still fails, it sends a fallback retry prompt.
- **Chunk Traceability**: Every generated question maintains a strict relational tie (`chunk_id`) to the specific PDF segment it was derived from.
- **Adaptive Difficulty Mechanics**: The engine analyzes the last 5 answers from the student. If their accuracy is >= 80%, they are served "hard" questions. If >= 50%, "medium". Otherwise, "easy".
- **Separation of Concerns**: The application strictly isolates database logic (`models/`), request-handling logic (`routers/`), and external APIs or heavy processing logic (`services/`).

---

## 🗄 Architecture & Database Schema

```mermaid
erDiagram
    SOURCE ||--o{ CHUNK : "splits into"
    CHUNK ||--o{ QUESTION : "generates"
    QUESTION ||--o{ STUDENT_ANSWER : "answered as"

    SOURCE {
        int id PK
        string filename
        string subject
        string grade
        datetime created_at
    }
    
    CHUNK {
        int id PK
        int source_id FK
        int chunk_index
        string topic
        text text
    }
    
    QUESTION {
        int id PK
        int chunk_id FK
        string question_text
        string question_type
        json options
        string answer
        string difficulty
        datetime created_at
    }
    
    STUDENT_ANSWER {
        int id PK
        string student_id
        int question_id FK
        string selected_answer
        boolean is_correct
        datetime submitted_at
    }
```

---

## 🚀 Setup Instructions

1. **Clone or Download the Repository**

2. **Create a Virtual Environment & Install Dependencies:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. **Environment Setup:**
   Duplicate the `.env.example` file and rename it to `.env`.
   Insert your strict Groq API credentials.
   ```
   GROQ_API_KEY=gsk_your_api_key_here
   DATABASE_URL=sqlite:///./peblo.db
   ```

4. **Launch the Server:**
   ```bash
   uvicorn main:app --reload
   ```

---

## 📡 API Endpoints & Examples

### 1. Ingest PDF (`POST /ingest`)
Upload a PDF, extract its content, and split it into DB chunks.
- **Request form-data**: `file`, `subject`, `grade`
- **Response**:
```json
{
  "source_id": 1,
  "num_chunks": 4,
  "preview": "Peblo Quiz Engine Dummy Content. This is a test document..."
}
```

### 2. Generate Quiz questions (`POST /quiz/generate`)
Trigger LLM extraction for the chunks of a specific source.
- **Request body**:
```json
{
  "source_id": 1,
  "questions_per_chunk": 3
}
```
- **Response**:
```json
{
  "total_questions": 12,
  "sample_questions": [
    {
      "question": "What is the capital of France?",
      "type": "MCQ",
      "options": ["London", "Berlin", "Paris", "Madrid"],
      "answer": "Paris",
      "difficulty": "easy"
    }
  ]
}
```

### 3. Retrieve Quizzes (`GET /quiz`)
Retrieve questions dynamically. Does NOT expose answers.
- **Query Params**: `topic` (opt), `difficulty` (opt), `student_id` (opt), `limit` (opt, default 10)
- **Behavior**: If `student_id` is supplied without `difficulty`, it queries the student's history to auto-determine the required difficulty level.
- **Response**:
```json
[
  {
    "id": 1,
    "question_text": "What is the capital of France?",
    "question_type": "MCQ",
    "options": ["London", "Berlin", "Paris", "Madrid"],
    "difficulty": "easy"
  }
]
```

### 4. Submit Answer (`POST /answers/submit`)
Validate a student's answer.
- **Request Body**:
```json
{
  "student_id": "test_student_1",
  "question_id": 1,
  "selected_answer": "Paris"
}
```
- **Response**:
```json
{
  "is_correct": true,
  "correct_answer": "Paris",
  "explanation": "Great job!"
}
```

### 5. Check Student Progress (`GET /answers/progress/{student_id}`)
Retrieve statistics on correct counts, ratio, and currently recommended difficulty bracket.
- **Response**:
```json
{
  "total_answered": 5,
  "total_correct": 4,
  "accuracy_percentage": 80.0,
  "current_recommended_difficulty": "hard"
}
```
