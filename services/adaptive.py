from sqlalchemy.orm import Session
from models.database import StudentAnswer

def get_recommended_difficulty(student_id: str, db: Session) -> str:
    """
    Adaptive logic to determine appropriate difficulty based on last 5 answers
    """
    # Fetch last 5 answers for this student, ordered by submission time descending
    recent_answers = db.query(StudentAnswer)\
        .filter(StudentAnswer.student_id == student_id)\
        .order_by(StudentAnswer.submitted_at.desc())\
        .limit(5)\
        .all()
        
    if not recent_answers:
        # if no history -> return "easy"
        return "easy"
        
    # Calculate correct rate
    correct_count = sum(1 for a in recent_answers if a.is_correct)
    correct_rate = correct_count / len(recent_answers)
    
    # if correct_rate >= 0.8 -> return "hard"
    if correct_rate >= 0.8:
        return "hard"
    # if correct_rate >= 0.5 -> return "medium"
    elif correct_rate >= 0.5:
        return "medium"
    # else -> return "easy"
    else:
        return "easy"
