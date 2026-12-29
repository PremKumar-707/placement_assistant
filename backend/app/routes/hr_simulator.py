# AI-Powered Realistic Visual HR Interview Simulator Routes

import json
import asyncio
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import select, and_

from app.ai_service import evaluate_hr_answer, parse_resume_text
from app.database import get_db
from app.models import Student, InterviewSession, InterviewQuestion, InterviewTranscript, InterviewEvaluation, InterviewResume
from app.security import get_current_student
from app.schemas import (
    InterviewSessionCreate,
    InterviewSessionOut,
    InterviewQuestionOut,
    InterviewAnswerSubmit,
    InterviewResultOut,
    InterviewEvaluationOut,
    InterviewResumeOut,
    HRStats,
)
router = APIRouter()

# --- Session Management ---


@router.post("/setup", response_model=InterviewSessionOut)
def create_interview_session(
    payload: InterviewSessionCreate,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    """Create a new HR interview session with setup parameters."""
    # Check if there's an existing incomplete session
    stmt = select(InterviewSession).where(
        and_(InterviewSession.student_id == current_student.id, InterviewSession.status == "in_progress")
    )
    existing = db.scalar(stmt)
    if existing:
        existing.status = "completed"
        existing.ended_at = datetime.now(timezone.utc)
        db.add(existing)
        db.commit()
        db.refresh(existing)

    session = InterviewSession(
        student_id=current_student.id,
        job_role=payload.job_role,
        experience_level=payload.experience_level,
        difficulty_level=payload.difficulty_level,
        duration_minutes=payload.duration_minutes,
        language=payload.language,
        avatar_id=payload.avatar_id,
        voice_id=payload.voice_id,
        resume_content=payload.resume_content,
        status="setup",
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    return _serialize_session(session)


def _serialize_session(row: InterviewSession) -> InterviewSessionOut:
    return InterviewSessionOut(
        id=row.id,
        student_id=row.student_id,
        job_role=row.job_role,
        experience_level=row.experience_level,
        difficulty_level=row.difficulty_level,
        duration_minutes=row.duration_minutes,
        language=row.language,
        avatar_id=row.avatar_id,
        voice_id=row.voice_id,
        resume_content=row.resume_content,
        status=row.status,
        started_at=row.started_at,
        ended_at=row.ended_at,
        created_at=row.created_at,
    )


@router.get("/sessions", response_model=List[InterviewSessionOut])
def list_sessions(
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    """List all interview sessions for the current student."""
    stmt = select(InterviewSession).where(InterviewSession.student_id == current_student.id).order_by(InterviewSession.created_at.desc())
    result = db.execute(stmt)
    return [_serialize_session(row) for row in result.scalars().all()]


@router.get("/sessions/{session_id}", response_model=InterviewSessionOut)
def get_session(
    session_id: int,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    """Get a specific interview session."""
    stmt = select(InterviewSession).where(
        and_(InterviewSession.id == session_id, InterviewSession.student_id == current_student.id)
    )
    session = db.scalar(stmt)
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")
    return _serialize_session(session)
# --- Question Flow ---

@router.get("/sessions/{session_id}/questions", response_model=List[InterviewQuestionOut])
def list_session_questions(
    session_id: int,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    """List all questions for a session."""
    from app.models import InterviewQuestion

    stmt = select(InterviewQuestion).where(InterviewQuestion.session_id == session_id).order_by(InterviewQuestion.order_index)
    result = db.execute(stmt)
    return result.scalars().all()


@router.post("/sessions/{session_id}/start", response_model=InterviewSessionOut)
def start_interview_session(
    session_id: int,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    """Start the HR interview session."""
    from app.models import InterviewSession

    stmt = select(InterviewSession).where(
        and_(InterviewSession.id == session_id, InterviewSession.student_id == current_student.id)
    )
    session = db.scalar(stmt)
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")
    if session.status != "setup":
        raise HTTPException(status_code=400, detail="Session is not in setup state")

    session.status = "in_progress"
    session.started_at = datetime.now(timezone.utc)
    db.add(session)
    db.commit()
    db.refresh(session)
    return _serialize_session(session)


@router.post("/sessions/{session_id}/finish", response_model=InterviewSessionOut)
def finish_interview_session(
    session_id: int,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    """Finish the HR interview session."""
    from app.models import InterviewSession, InterviewEvaluation, InterviewTranscript

    stmt = select(InterviewSession).where(
        and_(InterviewSession.id == session_id, InterviewSession.student_id == current_student.id)
    )
    session = db.scalar(stmt)
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")

    session.status = "completed"
    session.ended_at = datetime.now(timezone.utc)
    db.add(session)
    db.commit()
    db.refresh(session)

    # Generate final evaluation if we have transcripts
    eval_stmt = select(InterviewEvaluation).where(InterviewEvaluation.session_id == session_id)
    eval_result = db.scalar(eval_stmt)
    if not eval_result:
        # Create summary evaluation based on all transcripts
        transcripts_stmt = select(InterviewTranscript).where(InterviewTranscript.session_id == session_id)
        transcripts_result = db.execute(transcripts_stmt)
        transcripts = transcripts_result.scalars().all()

        if transcripts:
            evaluation = generate_final_evaluation(session, transcripts)
            eval_row = InterviewEvaluation(
                session_id=session.id,
                participant_name=current_student.name,
                overall_score=evaluation["overall_score"],
                communication=evaluation["communication"],
                answer_relevance=evaluation["answer_relevance"],
                fluency=evaluation["fluency"],
                logical_thinking=evaluation["logical_thinking"],
                problem_solving=evaluation["problem_solving"],
                professionalism=evaluation["professionalism"],
                answer_structure=evaluation["answer_structure"],
                has_speech_data=True,
                strengths=evaluation["strengths"],
                improvements=evaluation["improvements"],
                evidence_quotes=evaluation["evidence_quotes"],
                summary=evaluation["summary"],
            )
            db.add(eval_row)
            db.commit()

    return _serialize_session(session)

# --- Resume Upload ---

@router.post("/resume/upload", response_model=InterviewResumeOut)
def upload_resume(
    file: UploadFile = File(...),
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    """Upload and parse a resume file."""
    import os

    # Create uploads directory if needed
    upload_dir = f"uploads/resumes/{current_student.id}"
    os.makedirs(upload_dir, exist_ok=True)

    file_path = f"{upload_dir}/{file.filename}"
    with open(file_path, "wb") as f:
        content = file.file.read()
        f.write(content)

    # Parse the resume
    parse_result = parse_resume_text(content)

    resume_entry = InterviewResume(
        student_id=current_student.id,
        original_filename=file.filename,
        file_path=file_path,
        parsed_text=parse_result.get("parsed_text"),
        skills_extracted=json.dumps(parse_result.get("skills_extracted", [])),
        experience_extracted=json.dumps(parse_result.get("experience_extracted", [])),
        projects_extracted=json.dumps(parse_result.get("projects_extracted", [])),
    )
    db.add(resume_entry)
    db.commit()
    db.refresh(resume_entry)

    return InterviewResumeOut(
        id=resume_entry.id,
        student_id=resume_entry.student_id,
        original_filename=resume_entry.original_filename,
        file_path=resume_entry.file_path,
        parsed_text=resume_entry.parsed_text,
        skills_extracted=json.loads(resume_entry.skills_extracted),
        experience_extracted=json.loads(resume_entry.experience_extracted),
        projects_extracted=json.loads(resume_entry.projects_extracted),
        created_at=resume_entry.created_at,
    )