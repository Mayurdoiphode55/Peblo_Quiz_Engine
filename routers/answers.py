from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from models.database import get_db, Question, StudentAnswer

router = APIRouter(prefix="/answers", tags=["answers"])

class SubmitAnswerRequest(BaseModel):
    student_id: str
    question_id: int
    selected_answer: str

class SubmitAnswerResponse(BaseModel):
    is_correct: bool
    correct_answer: str
    explanation: str | None = None

class StudentProgressResponse(BaseModel):
    total_answered: int
    total_correct: int
    accuracy_percentage: float
    current_recommended_difficulty: str

@router.post("/submit", response_model=SubmitAnswerResponse)
def submit_answer(request: SubmitAnswerRequest, db: Session = Depends(get_db)):
    # Get the question to check the true answer
    question = db.query(Question).filter(Question.id == request.question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
        
    # Simple strict string comparison for exact matches
    # In a real app we might normalize whitespace and cases
    is_correct = request.selected_answer.strip().lower() == question.answer.strip().lower()
    
    # Save the student's answer
    student_answer = StudentAnswer(
        student_id=request.student_id,
        question_id=request.question_id,
        selected_answer=request.selected_answer,
        is_correct=is_correct
    )
    db.add(student_answer)
    db.commit()
    
    return SubmitAnswerResponse(
        is_correct=is_correct,
        correct_answer=question.answer,
        explanation="Keep practicing!" if not is_correct else "Great job!"
    )

@router.get("/progress/{student_id}", response_model=StudentProgressResponse)
def get_student_progress(student_id: str, db: Session = Depends(get_db)):
    answers = db.query(StudentAnswer).filter(StudentAnswer.student_id == student_id).all()
    
    total_answered = len(answers)
    if total_answered == 0:
        return StudentProgressResponse(
            total_answered=0,
            total_correct=0,
            accuracy_percentage=0.0,
            current_recommended_difficulty="easy"
        )
        
    total_correct = sum(1 for a in answers if a.is_correct)
    accuracy = (total_correct / total_answered) * 100
    
    # We use adaptive.py directly to get the current difficulty
    from services.adaptive import get_recommended_difficulty
    current_difficulty = get_recommended_difficulty(student_id, db)
    
    return StudentProgressResponse(
        total_answered=total_answered,
        total_correct=total_correct,
        accuracy_percentage=round(accuracy, 2),
        current_recommended_difficulty=current_difficulty
    )
