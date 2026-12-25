# AI-Based Placement Training App - Programming Routes

import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.ai_service import run_python_code
from app.database import get_db
from app.models import CodingResult, ProgrammingQuestion, Student
from app.schemas import (
    CodeRunRequest,
    CodingResultOut,
    ProgrammingQuestionOut,
    ProgrammingStats,
    TestCasePreview,
    TestCaseResult,
)
from app.security import get_current_student

router = APIRouter()


def _serialize_question(q: ProgrammingQuestion) -> ProgrammingQuestionOut:
    try:
        raw_tests = json.loads(q.test_cases or "[]")
    except json.JSONDecodeError:
        raw_tests = []
    try:
        hints = json.loads(q.hints or "[]")
    except json.JSONDecodeError:
        hints = []
    test_previews = [
        TestCasePreview(
            label=tc.get("label", f"Test {i + 1}"),
            input=tc.get("input"),
            expected=tc.get("expected"),
        )
        for i, tc in enumerate(raw_tests)
    ]
    return ProgrammingQuestionOut(
        id=q.id,
        title=q.title,
        problem_statement=q.problem_statement,
        difficulty_level=q.difficulty_level,
        language=q.language or "python",
        function_name=q.function_name,
        starter_code=q.starter_code,
        test_cases=test_previews,
        hints=hints,
    )


def _serialize_result(row: CodingResult) -> CodingResultOut:
    try:
        raw = json.loads(row.test_results or "[]")
    except json.JSONDecodeError:
        raw = []
    return CodingResultOut(
        id=row.id,
        question_id=row.question_id,
        question_title=row.question.title if row.question else "",
        code=row.code,
        language=row.language or "python",
        passed=row.passed,
        passed_count=row.passed_count or 0,
        total_count=row.total_count or 0,
        test_results=[TestCaseResult(**tc) for tc in raw],
        error_message=row.error_message,
        execution_time=row.execution_time or 0.0,
        memory_usage=row.memory_usage or 0,
        created_at=row.created_at,
    )


@router.get("/questions", response_model=List[ProgrammingQuestionOut])
def list_questions(
    difficulty: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(ProgrammingQuestion)
    if difficulty and difficulty != "All":
        query = query.filter(ProgrammingQuestion.difficulty_level == difficulty)
    return [_serialize_question(q) for q in query.order_by(ProgrammingQuestion.id).all()]


@router.get("/questions/{question_id}", response_model=ProgrammingQuestionOut)
def get_question(question_id: int, db: Session = Depends(get_db)):
    q = db.query(ProgrammingQuestion).filter(ProgrammingQuestion.id == question_id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Programming question not found.")
    return _serialize_question(q)


@router.post("/run", response_model=CodingResultOut)
def run_code(
    payload: CodeRunRequest,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    q = db.query(ProgrammingQuestion).filter(ProgrammingQuestion.id == payload.question_id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Programming question not found.")

    test_cases = json.loads(q.test_cases or "[]")
    outcome = run_python_code(payload.code, q.function_name, test_cases)

    return CodingResultOut(
        id=None,
        question_id=q.id,
        question_title=q.title,
        code=payload.code,
        language=payload.language,
        passed=outcome["passed"],
        passed_count=outcome["passed_count"],
        total_count=outcome["total_count"],
        test_results=[TestCaseResult(**tc) for tc in outcome["test_results"]],
        error_message=outcome["error_message"],
        execution_time=outcome["execution_time"],
        memory_usage=outcome["memory_usage"],
    )


@router.post("/submit", response_model=CodingResultOut)
def submit_code(
    payload: CodeRunRequest,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    q = db.query(ProgrammingQuestion).filter(ProgrammingQuestion.id == payload.question_id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Programming question not found.")

    test_cases = json.loads(q.test_cases or "[]")
    outcome = run_python_code(payload.code, q.function_name, test_cases)

    row = CodingResult(
        student_id=current_student.id,
        question_id=q.id,
        code=payload.code,
        language=payload.language,
        passed=outcome["passed"],
        passed_count=outcome["passed_count"],
        total_count=outcome["total_count"],
        test_results=json.dumps(outcome["test_results"]),
        error_message=outcome["error_message"],
        execution_time=outcome["execution_time"],
        memory_usage=outcome["memory_usage"],
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return _serialize_result(row)


@router.get("/history", response_model=List[CodingResultOut])
def get_history(
    limit: int = Query(default=20, ge=1, le=100),
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(CodingResult)
        .filter(CodingResult.student_id == current_student.id)
        .order_by(CodingResult.created_at.desc())
        .limit(limit)
        .all()
    )
    return [_serialize_result(r) for r in rows]


@router.get("/stats", response_model=ProgrammingStats)
def get_stats(
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    total_questions = db.query(ProgrammingQuestion).count()
    rows = db.query(CodingResult).filter(CodingResult.student_id == current_student.id).all()
    total_submissions = len(rows)
    passed_rows = [r for r in rows if r.passed]
    solved_ids = sorted({r.question_id for r in passed_rows})
    pass_rate = round((len(passed_rows) / total_submissions) * 100, 1) if total_submissions else 0.0
    return ProgrammingStats(
        total_submissions=total_submissions,
        solved_count=len(solved_ids),
        total_questions=total_questions,
        pass_rate=pass_rate,
        solved_ids=solved_ids,
    )
