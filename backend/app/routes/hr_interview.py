# AI-Based Placement Training App - HR Interview Routes

import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.ai_service import evaluate_hr_answer
from app.database import get_db
from app.models import HRQuestion, InterviewResult, Student
from app.schemas import HRQuestionOut, HRStats, HRSubmitRequest, InterviewResultOut
from app.security import get_current_student

router = APIRouter()


def _serialize_result(row: InterviewResult) -> InterviewResultOut:
    try:
        strengths = json.loads(row.strengths or "[]")
    except json.JSONDecodeError:
        strengths = []
    try:
        improvements = json.loads(row.improvements or "[]")
    except json.JSONDecodeError:
        improvements = []
    return InterviewResultOut(
        id=row.id,
        student_id=row.student_id,
        question_id=row.question_id,
        question_text=row.question.question if row.question else "",
        category=row.question.category if row.question else "",
        answer=row.answer,
        feedback=row.feedback,
        strengths=strengths,
        improvements=improvements,
        score=row.score,
        created_at=row.created_at,
    )


@router.get("/categories", response_model=List[str])
def list_categories(db: Session = Depends(get_db)):
    rows = db.query(HRQuestion.category).distinct().order_by(HRQuestion.category).all()
    return [r[0] for r in rows]


@router.get("/questions", response_model=List[HRQuestionOut])
def list_questions(
    category: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(HRQuestion)
    if category and category != "All":
        query = query.filter(HRQuestion.category == category)
    return query.order_by(HRQuestion.id).all()


@router.post("/submit", response_model=InterviewResultOut)
def submit_answer(
    payload: HRSubmitRequest,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    question = db.query(HRQuestion).filter(HRQuestion.id == payload.question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="HR question not found.")

    evaluation = evaluate_hr_answer(
        question=question.question,
        category=question.category,
        answer=payload.answer,
    )

    row = InterviewResult(
        student_id=current_student.id,
        question_id=question.id,
        answer=payload.answer.strip(),
        feedback=evaluation["feedback"],
        strengths=json.dumps(evaluation["strengths"]),
        improvements=json.dumps(evaluation["improvements"]),
        score=evaluation["score"],
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return _serialize_result(row)


@router.get("/history", response_model=List[InterviewResultOut])
def get_history(
    limit: int = Query(default=20, ge=1, le=100),
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(InterviewResult)
        .filter(InterviewResult.student_id == current_student.id)
        .order_by(InterviewResult.created_at.desc())
        .limit(limit)
        .all()
    )
    return [_serialize_result(r) for r in rows]


@router.get("/stats", response_model=HRStats)
def get_stats(
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    rows = db.query(InterviewResult).filter(InterviewResult.student_id == current_student.id).all()
    if not rows:
        return HRStats(total_answers=0, avg_score=0.0, best_score=0.0, categories_practiced=0)
    categories = {r.question.category for r in rows if r.question}
    return HRStats(
        total_answers=len(rows),
        avg_score=round(sum(r.score for r in rows) / len(rows), 1),
        best_score=round(max(r.score for r in rows), 1),
        categories_practiced=len(categories),
    )
