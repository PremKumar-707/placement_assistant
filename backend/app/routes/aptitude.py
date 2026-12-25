# AI-Based Placement Training App - Aptitude Routes

from collections import defaultdict
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AptitudeQuestion, AptitudeScore, Student
from app.schemas import (
    AptitudeAnswerResult,
    AptitudeAnswerSubmit,
    AptitudeBatchResult,
    AptitudeBatchSubmit,
    AptitudeHistoryItem,
    AptitudeQuestionOut,
    AptitudeStats,
)
from app.security import get_current_student

router = APIRouter()


@router.get("/topics", response_model=List[str])
def list_topics(db: Session = Depends(get_db)):
    rows = db.query(AptitudeQuestion.topic).distinct().order_by(AptitudeQuestion.topic).all()
    return [r[0] for r in rows]


@router.get("/questions", response_model=List[AptitudeQuestionOut])
def get_questions(
    topic: Optional[str] = Query(default=None),
    difficulty: Optional[str] = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(AptitudeQuestion)
    if topic and topic != "All":
        query = query.filter(AptitudeQuestion.topic == topic)
    if difficulty and difficulty != "All":
        query = query.filter(AptitudeQuestion.difficulty_level == difficulty)
    return query.order_by(AptitudeQuestion.id).limit(limit).all()


@router.post("/submit", response_model=AptitudeAnswerResult)
def submit_answer(
    payload: AptitudeAnswerSubmit,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    question = db.query(AptitudeQuestion).filter(AptitudeQuestion.id == payload.question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found.")

    selected = payload.selected_answer.upper()
    is_correct = selected == question.correct_answer.upper()

    score = AptitudeScore(
        student_id=current_student.id,
        question_id=question.id,
        selected_answer=selected,
        is_correct=is_correct,
        time_taken=payload.time_taken,
    )
    db.add(score)
    db.commit()
    db.refresh(score)

    return AptitudeAnswerResult(
        id=score.id,
        question_id=question.id,
        selected_answer=selected,
        correct_answer=question.correct_answer,
        is_correct=is_correct,
        explanation=question.explanation or "",
        time_taken=payload.time_taken,
    )


@router.post("/submit-batch", response_model=AptitudeBatchResult)
def submit_batch(
    payload: AptitudeBatchSubmit,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    if not payload.answers:
        raise HTTPException(status_code=400, detail="No answers submitted.")

    results: List[AptitudeAnswerResult] = []
    correct_count = 0

    for item in payload.answers:
        question = db.query(AptitudeQuestion).filter(AptitudeQuestion.id == item.question_id).first()
        if not question:
            continue
        selected = item.selected_answer.upper()
        is_correct = selected == question.correct_answer.upper()
        if is_correct:
            correct_count += 1

        score = AptitudeScore(
            student_id=current_student.id,
            question_id=question.id,
            selected_answer=selected,
            is_correct=is_correct,
            time_taken=item.time_taken,
        )
        db.add(score)
        db.flush()

        results.append(AptitudeAnswerResult(
            id=score.id,
            question_id=question.id,
            selected_answer=selected,
            correct_answer=question.correct_answer,
            is_correct=is_correct,
            explanation=question.explanation or "",
            time_taken=item.time_taken,
        ))

    db.commit()
    total = len(results)
    accuracy = round((correct_count / total) * 100, 1) if total else 0.0
    return AptitudeBatchResult(total=total, correct=correct_count, accuracy=accuracy, results=results)


@router.get("/history", response_model=List[AptitudeHistoryItem])
def get_history(
    limit: int = Query(default=25, ge=1, le=100),
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(AptitudeScore)
        .filter(AptitudeScore.student_id == current_student.id)
        .order_by(AptitudeScore.created_at.desc())
        .limit(limit)
        .all()
    )
    items: List[AptitudeHistoryItem] = []
    for r in rows:
        q = r.question
        items.append(AptitudeHistoryItem(
            id=r.id,
            question_id=r.question_id,
            question=q.question if q else "",
            topic=q.topic if q else "",
            difficulty_level=q.difficulty_level if q else "",
            selected_answer=r.selected_answer,
            correct_answer=q.correct_answer if q else "",
            is_correct=r.is_correct,
            time_taken=r.time_taken,
            created_at=r.created_at,
        ))
    return items


@router.get("/stats", response_model=AptitudeStats)
def get_stats(
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    rows = db.query(AptitudeScore).filter(AptitudeScore.student_id == current_student.id).all()
    total = len(rows)
    correct = sum(1 for r in rows if r.is_correct)
    times = [r.time_taken for r in rows if r.time_taken is not None]
    avg_time = round(sum(times) / len(times), 1) if times else 0.0

    topic_map: dict[str, dict[str, int]] = defaultdict(lambda: {"attempted": 0, "correct": 0})
    for r in rows:
        topic = r.question.topic if r.question else "General"
        topic_map[topic]["attempted"] += 1
        if r.is_correct:
            topic_map[topic]["correct"] += 1

    by_topic = [
        {
            "topic": topic,
            "attempted": v["attempted"],
            "correct": v["correct"],
            "accuracy": round((v["correct"] / v["attempted"]) * 100, 1) if v["attempted"] else 0.0,
        }
        for topic, v in sorted(topic_map.items())
    ]

    return AptitudeStats(
        total_attempted=total,
        total_correct=correct,
        accuracy=round((correct / total) * 100, 1) if total else 0.0,
        avg_time_seconds=avg_time,
        by_topic=by_topic,
    )
