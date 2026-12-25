# AI-Based Placement Training App - Group Discussion Routes

import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.ai_service import evaluate_gd_response
from app.database import get_db
from app.models import GDFeedback, GDTopic, Student
from app.schemas import GDFeedbackOut, GDStats, GDSubmitRequest, GDTopicOut
from app.security import get_current_student

router = APIRouter()


def _serialize_topic(topic: GDTopic) -> GDTopicOut:
    try:
        key_points = json.loads(topic.key_points or "[]")
    except json.JSONDecodeError:
        key_points = []
    return GDTopicOut(
        id=topic.id,
        topic=topic.topic,
        description=topic.description,
        category=topic.category or "General",
        difficulty_level=topic.difficulty_level or "Medium",
        key_points=key_points,
    )


def _serialize_feedback(row: GDFeedback) -> GDFeedbackOut:
    try:
        strengths = json.loads(row.strengths or "[]")
    except json.JSONDecodeError:
        strengths = []
    try:
        improvements = json.loads(row.improvements or "[]")
    except json.JSONDecodeError:
        improvements = []
    return GDFeedbackOut(
        id=row.id,
        student_id=row.student_id,
        topic_id=row.topic_id,
        topic_title=row.topic.topic if row.topic else "",
        transcript=row.transcript,
        communication=row.communication,
        fluency=row.fluency,
        grammar=row.grammar,
        vocabulary=row.vocabulary,
        confidence=row.confidence,
        content_relevance=row.content_relevance,
        participation=row.participation,
        total_score=row.total_score,
        strengths=strengths,
        improvements=improvements,
        summary=row.summary or "",
        created_at=row.created_at,
    )


@router.get("/topics", response_model=List[GDTopicOut])
def list_topics(db: Session = Depends(get_db)):
    rows = db.query(GDTopic).order_by(GDTopic.id).all()
    return [_serialize_topic(r) for r in rows]


@router.post("/submit", response_model=GDFeedbackOut)
def submit_gd_response(
    payload: GDSubmitRequest,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    topic = db.query(GDTopic).filter(GDTopic.id == payload.topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="GD topic not found.")

    try:
        key_points = json.loads(topic.key_points or "[]")
    except json.JSONDecodeError:
        key_points = []

    evaluation = evaluate_gd_response(
        topic_title=topic.topic,
        description=topic.description,
        key_points=key_points,
        transcript=payload.transcript,
    )

    feedback = GDFeedback(
        student_id=current_student.id,
        topic_id=topic.id,
        transcript=payload.transcript.strip(),
        communication=evaluation["communication"],
        fluency=evaluation["fluency"],
        grammar=evaluation["grammar"],
        vocabulary=evaluation["vocabulary"],
        confidence=evaluation["confidence"],
        content_relevance=evaluation["content_relevance"],
        participation=evaluation["participation"],
        total_score=evaluation["total_score"],
        strengths=json.dumps(evaluation["strengths"]),
        improvements=json.dumps(evaluation["improvements"]),
        summary=evaluation["summary"],
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    return _serialize_feedback(feedback)


@router.get("/history", response_model=List[GDFeedbackOut])
def get_history(
    limit: int = Query(default=20, ge=1, le=100),
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(GDFeedback)
        .filter(GDFeedback.student_id == current_student.id)
        .order_by(GDFeedback.created_at.desc())
        .limit(limit)
        .all()
    )
    return [_serialize_feedback(r) for r in rows]


@router.get("/stats", response_model=GDStats)
def get_stats(
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    rows = db.query(GDFeedback).filter(GDFeedback.student_id == current_student.id).all()
    if not rows:
        return GDStats(
            total_sessions=0,
            avg_score=0.0,
            best_score=0.0,
            averages={
                "communication": 0.0,
                "fluency": 0.0,
                "grammar": 0.0,
                "vocabulary": 0.0,
                "confidence": 0.0,
                "content_relevance": 0.0,
                "participation": 0.0,
            },
        )
    n = len(rows)
    return GDStats(
        total_sessions=n,
        avg_score=round(sum(r.total_score for r in rows) / n, 1),
        best_score=round(max(r.total_score for r in rows), 1),
        averages={
            "communication": round(sum(r.communication for r in rows) / n, 1),
            "fluency": round(sum(r.fluency for r in rows) / n, 1),
            "grammar": round(sum(r.grammar for r in rows) / n, 1),
            "vocabulary": round(sum(r.vocabulary for r in rows) / n, 1),
            "confidence": round(sum(r.confidence for r in rows) / n, 1),
            "content_relevance": round(sum(r.content_relevance for r in rows) / n, 1),
            "participation": round(sum(r.participation for r in rows) / n, 1),
        },
    )
