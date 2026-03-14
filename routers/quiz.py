from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional

from models.database import get_db, Source, Chunk, Question
from services.llm_service import generate_questions_for_chunk
# We'll build adaptive.py next, but import it assuming it will exist
from services.adaptive import get_recommended_difficulty

router = APIRouter(prefix="/quiz", tags=["quiz"])

class GenerateQuizRequest(BaseModel):
    source_id: int
    questions_per_chunk: int = 3

class GenerateQuizResponse(BaseModel):
    total_questions: int
    sample_questions: list[dict]

class QuestionResponse(BaseModel):
    id: int
    question_text: str
    question_type: str
    options: list[str] | None
    difficulty: str

@router.post("/generate", response_model=GenerateQuizResponse)
async def generate_quiz(request: GenerateQuizRequest, db: Session = Depends(get_db)):
    # Verify source exists
    source = db.query(Source).filter(Source.id == request.source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
        
    chunks = db.query(Chunk).filter(Chunk.source_id == request.source_id).all()
    if not chunks:
        raise HTTPException(status_code=404, detail="No chunks found for this source")

    all_questions_generated = []

    # Iterate through chunks and generate questions
    for chunk in chunks:
        generated_questions = await generate_questions_for_chunk(
            chunk.text, 
            request.questions_per_chunk
        )
        
        # Save to database
        for q_data in generated_questions:
            db_question = Question(
                chunk_id=chunk.id,
                question_text=q_data.get("question", ""),
                question_type=q_data.get("type", "MCQ"),
                options=q_data.get("options", []),
                answer=q_data.get("answer", ""),
                difficulty=q_data.get("difficulty", "medium")
            )
            db.add(db_question)
            all_questions_generated.append(q_data)
            
    db.commit()

    if not all_questions_generated:
        raise HTTPException(
            status_code=500, 
            detail="Failed to generate any questions. The LLM might be unavailable or returning invalid formats."
        )

    return GenerateQuizResponse(
        total_questions=len(all_questions_generated),
        sample_questions=all_questions_generated[:3]
    )

@router.get("", response_model=list[QuestionResponse])
def get_quiz(
    topic: Optional[str] = None,
    difficulty: Optional[str] = None,
    student_id: Optional[str] = None,
    limit: int = Query(10, gt=0, le=50),
    db: Session = Depends(get_db)
):
    query = db.query(Question)
    
    # Optional filtering by topic (which corresponds to chunk.topic or source.subject)
    if topic:
        query = query.join(Chunk).filter(Chunk.topic.ilike(f"%{topic}%"))
        
    # Handle difficulty
    effective_difficulty = difficulty
    if student_id and not difficulty:
        # If student_id is provided but no explicit difficulty, use adaptive logic
        effective_difficulty = get_recommended_difficulty(student_id, db)
        
    if effective_difficulty:
        query = query.filter(Question.difficulty == effective_difficulty)
        
    questions = query.order_by(func.random()).limit(limit).all()
    
    # Fallback logic: if student is "hard" but we only have "medium" or "easy" questions left for this topic
    if not questions and effective_difficulty in ["hard", "medium"]:
        fallback_diff = "medium" if effective_difficulty == "hard" else "easy"
        fallback_query = db.query(Question)
        if topic:
             fallback_query = fallback_query.join(Chunk).filter(Chunk.topic.ilike(f"%{topic}%"))
        questions = fallback_query.filter(Question.difficulty == fallback_diff).order_by(func.random()).limit(limit).all()
        
        # If still empty, try "easy"
        if not questions and fallback_diff == "medium":
             fallback_query = db.query(Question)
             if topic:
                 fallback_query = fallback_query.join(Chunk).filter(Chunk.topic.ilike(f"%{topic}%"))
             questions = fallback_query.filter(Question.difficulty == "easy").order_by(func.random()).limit(limit).all()

    # Exclude answer field in response mapping
    return [
        QuestionResponse(
            id=q.id,
            question_text=q.question_text,
            question_type=q.question_type,
            options=q.options,
            difficulty=q.difficulty
        ) for q in questions
    ]
