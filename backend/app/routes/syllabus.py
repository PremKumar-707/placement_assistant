# AI-Based Placement Training App - Aptitude Study Syllabus Routes

import json
import random
from collections import defaultdict
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    Student,
    SyllabusMockTest,
    SyllabusProgress,
    SyllabusQuestion,
    SyllabusTopic,
)
from app.schemas import (
    SyllabusCategorySummary,
    SyllabusCompleteRequest,
    SyllabusFormula,
    SyllabusMockAnswerReview,
    SyllabusMockBreakdownItem,
    SyllabusMockHistoryItem,
    SyllabusMockStartOut,
    SyllabusMockStartRequest,
    SyllabusMockSubmitRequest,
    SyllabusMockTestResult,
    SyllabusOverviewOut,
    SyllabusOverviewStats,
    SyllabusPracticeResult,
    SyllabusPracticeSubmit,
    SyllabusQuestionOut,
    SyllabusTopicDetail,
    SyllabusTopicSummary,
    SyllabusWorkedExample,
)
from app.security import get_current_student
from app.syllabus_seed import CATEGORY_META

router = APIRouter()


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _loads_list(raw: Optional[str]) -> list:
    if not raw:
        return []
    try:
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, list) else []
    except Exception:
        return []


def _loads_dict(raw: Optional[str]) -> dict:
    if not raw:
        return {}
    try:
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, dict) else {}
    except Exception:
        return {}


def _topic_status(progress: Optional[SyllabusProgress]) -> str:
    if not progress:
        return "not_started"
    if progress.is_completed:
        return "completed"
    if progress.mcqs_attempted > 0:
        return "in_progress"
    return "not_started"


def _accuracy(correct: int, attempted: int) -> float:
    return round((correct / attempted) * 100, 1) if attempted > 0 else 0.0


def _verdict(score: float) -> str:
    if score >= 85:
        return "Placement Ready"
    if score >= 70:
        return "Strong Performance"
    if score >= 50:
        return "Good Progress"
    return "Needs Practice"


def _build_topic_summary(
    topic: SyllabusTopic,
    question_count: int,
    progress: Optional[SyllabusProgress],
) -> SyllabusTopicSummary:
    attempted = progress.mcqs_attempted if progress else 0
    correct = progress.mcqs_correct if progress else 0
    is_completed = bool(progress.is_completed) if progress else False
    return SyllabusTopicSummary(
        id=topic.id,
        slug=topic.slug,
        title=topic.title,
        category=topic.category,
        description=topic.description,
        difficulty_level=topic.difficulty_level,
        estimated_minutes=topic.estimated_minutes,
        order_index=topic.order_index,
        question_count=question_count,
        is_completed=is_completed,
        completed_at=progress.completed_at if progress else None,
        mcqs_attempted=attempted,
        mcqs_correct=correct,
        accuracy=_accuracy(correct, attempted),
        status=_topic_status(progress),
        key_concepts=_loads_list(topic.key_concepts),
    )


def _get_or_create_progress(db: Session, student_id: int, topic_id: int) -> SyllabusProgress:
    progress = (
        db.query(SyllabusProgress)
        .filter(
            SyllabusProgress.student_id == student_id,
            SyllabusProgress.topic_id == topic_id,
        )
        .first()
    )
    if not progress:
        progress = SyllabusProgress(
            student_id=student_id,
            topic_id=topic_id,
            is_completed=False,
            mcqs_attempted=0,
            mcqs_correct=0,
        )
        db.add(progress)
        db.flush()
    return progress


def _question_to_out(q: SyllabusQuestion, topic: SyllabusTopic) -> SyllabusQuestionOut:
    return SyllabusQuestionOut(
        id=q.id,
        topic_id=topic.id,
        topic_slug=topic.slug,
        topic_title=topic.title,
        category=topic.category,
        question=q.question,
        option_a=q.option_a,
        option_b=q.option_b,
        option_c=q.option_c,
        option_d=q.option_d,
        difficulty_level=q.difficulty_level,
    )


def _build_mock_result_from_record(record: SyllabusMockTest) -> SyllabusMockTestResult:
    answers_raw = _loads_list(record.answers_detail)
    answers_detail = [SyllabusMockAnswerReview(**a) for a in answers_raw]

    attempted_count = sum(1 for a in answers_detail if a.selected_answer)
    incorrect_count = sum(1 for a in answers_detail if a.selected_answer and not a.is_correct)
    skipped_count = max(0, record.total_questions - attempted_count)
    accuracy_pct = _accuracy(record.correct_count, attempted_count)
    avg_time = round(record.time_taken_seconds / record.total_questions, 1) if record.total_questions else 0.0

    cat_raw = _loads_dict(record.category_breakdown)
    category_breakdown = [
        SyllabusMockBreakdownItem(
            name=name,
            total=v.get("total", 0),
            attempted=v.get("attempted", 0),
            correct=v.get("correct", 0),
            accuracy=v.get("accuracy", 0.0),
        )
        for name, v in cat_raw.items()
    ]

    topic_raw = _loads_dict(record.topic_breakdown)
    topic_breakdown = [
        SyllabusMockBreakdownItem(
            name=v.get("name", key),
            slug=v.get("slug", key),
            category=v.get("category"),
            total=v.get("total", 0),
            attempted=v.get("attempted", 0),
            correct=v.get("correct", 0),
            accuracy=v.get("accuracy", 0.0),
        )
        for key, v in sorted(topic_raw.items(), key=lambda kv: kv[1].get("accuracy", 0.0))
    ]

    strong_topics = [t.name for t in topic_breakdown if t.accuracy >= 70 and t.attempted > 0]
    weak_topics = [t.name for t in topic_breakdown if t.accuracy < 60]

    return SyllabusMockTestResult(
        id=record.id,
        title=record.title,
        category=record.category,
        total_questions=record.total_questions,
        attempted_count=attempted_count,
        correct_count=record.correct_count,
        incorrect_count=incorrect_count,
        skipped_count=skipped_count,
        score_percent=record.score_percent,
        accuracy_percent=accuracy_pct,
        time_taken_seconds=record.time_taken_seconds,
        avg_time_per_question=avg_time,
        verdict=_verdict(record.score_percent),
        category_breakdown=category_breakdown,
        topic_breakdown=topic_breakdown,
        strong_topics=strong_topics,
        weak_topics=weak_topics,
        answers_detail=answers_detail,
        created_at=record.created_at,
    )


@router.get("/overview", response_model=SyllabusOverviewOut)
def get_syllabus_overview(
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    topics = (
        db.query(SyllabusTopic)
        .order_by(SyllabusTopic.category, SyllabusTopic.order_index, SyllabusTopic.id)
        .all()
    )
    progress_rows = (
        db.query(SyllabusProgress)
        .filter(SyllabusProgress.student_id == current_student.id)
        .all()
    )
    progress_map = {p.topic_id: p for p in progress_rows}

    q_counts: dict[int, int] = defaultdict(int)
    for (tid,) in db.query(SyllabusQuestion.topic_id).all():
        q_counts[tid] += 1

    grouped: dict[str, List[SyllabusTopic]] = defaultdict(list)
    for t in topics:
        grouped[t.category].append(t)

    categories: List[SyllabusCategorySummary] = []
    total_topics = 0
    total_completed = 0
    total_in_progress = 0
    total_questions = 0
    total_attempted = 0
    total_correct = 0

    for meta in CATEGORY_META:
        cat_name = meta["name"]
        cat_topics = sorted(grouped.get(cat_name, []), key=lambda x: (x.order_index, x.id))
        summaries = [
            _build_topic_summary(t, q_counts[t.id], progress_map.get(t.id))
            for t in cat_topics
        ]
        c_total = len(summaries)
        c_completed = sum(1 for s in summaries if s.is_completed)
        c_in_progress = sum(1 for s in summaries if s.status == "in_progress")
        c_questions = sum(s.question_count for s in summaries)
        c_attempted = sum(s.mcqs_attempted for s in summaries)
        c_correct = sum(s.mcqs_correct for s in summaries)
        c_pct = round((c_completed / c_total) * 100, 1) if c_total else 0.0

        categories.append(
            SyllabusCategorySummary(
                name=cat_name,
                description=meta["description"],
                total_topics=c_total,
                completed_topics=c_completed,
                in_progress_topics=c_in_progress,
                total_questions=c_questions,
                mcqs_attempted=c_attempted,
                mcqs_correct=c_correct,
                accuracy=_accuracy(c_correct, c_attempted),
                progress_percent=c_pct,
                topics=summaries,
            )
        )

        total_topics += c_total
        total_completed += c_completed
        total_in_progress += c_in_progress
        total_questions += c_questions
        total_attempted += c_attempted
        total_correct += c_correct

    mock_rows = (
        db.query(SyllabusMockTest)
        .filter(SyllabusMockTest.student_id == current_student.id)
        .all()
    )
    mock_count = len(mock_rows)
    avg_mock = round(sum(m.score_percent for m in mock_rows) / mock_count, 1) if mock_count else 0.0
    best_mock = round(max((m.score_percent for m in mock_rows), default=0.0), 1)

    stats = SyllabusOverviewStats(
        total_topics=total_topics,
        completed_topics=total_completed,
        in_progress_topics=total_in_progress,
        completion_percent=round((total_completed / total_topics) * 100, 1) if total_topics else 0.0,
        total_questions=total_questions,
        mcqs_attempted=total_attempted,
        mcqs_correct=total_correct,
        mcq_accuracy=_accuracy(total_correct, total_attempted),
        mock_tests_taken=mock_count,
        avg_mock_score=avg_mock,
        best_mock_score=best_mock,
    )

    return SyllabusOverviewOut(stats=stats, categories=categories)


@router.get("/topics", response_model=List[SyllabusTopicSummary])
def list_syllabus_topics(
    category: Optional[str] = Query(default=None),
    difficulty: Optional[str] = Query(default=None),
    status: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    query = db.query(SyllabusTopic)
    if category and category != "All":
        query = query.filter(SyllabusTopic.category == category)
    if difficulty and difficulty != "All":
        query = query.filter(SyllabusTopic.difficulty_level == difficulty)

    topics = query.order_by(SyllabusTopic.category, SyllabusTopic.order_index, SyllabusTopic.id).all()
    progress_rows = (
        db.query(SyllabusProgress)
        .filter(SyllabusProgress.student_id == current_student.id)
        .all()
    )
    progress_map = {p.topic_id: p for p in progress_rows}

    q_counts: dict[int, int] = defaultdict(int)
    for (tid,) in db.query(SyllabusQuestion.topic_id).all():
        q_counts[tid] += 1

    term = (search or "").strip().lower()
    results: List[SyllabusTopicSummary] = []
    for t in topics:
        summary = _build_topic_summary(t, q_counts[t.id], progress_map.get(t.id))
        if status and status != "all" and summary.status != status:
            continue
        if term:
            haystack = " ".join(
                [summary.title, summary.description, summary.category, " ".join(summary.key_concepts)]
            ).lower()
            if term not in haystack:
                continue
        results.append(summary)
    return results


@router.get("/topics/{slug}", response_model=SyllabusTopicDetail)
def get_topic_detail(
    slug: str,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    topic = db.query(SyllabusTopic).filter(SyllabusTopic.slug == slug).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Syllabus topic not found.")

    progress = (
        db.query(SyllabusProgress)
        .filter(
            SyllabusProgress.student_id == current_student.id,
            SyllabusProgress.topic_id == topic.id,
        )
        .first()
    )
    questions = (
        db.query(SyllabusQuestion)
        .filter(SyllabusQuestion.topic_id == topic.id)
        .order_by(SyllabusQuestion.id)
        .all()
    )
    base = _build_topic_summary(topic, len(questions), progress)
    formulas = [SyllabusFormula(**f) for f in _loads_list(topic.formulas)]
    worked_examples = [SyllabusWorkedExample(**e) for e in _loads_list(topic.worked_examples)]

    return SyllabusTopicDetail(
        **base.model_dump(),
        overview=topic.overview,
        formulas=formulas,
        worked_examples=worked_examples,
        tips=_loads_list(topic.tips),
        questions=[_question_to_out(q, topic) for q in questions],
    )


@router.post("/topics/{slug}/complete", response_model=SyllabusTopicSummary)
def toggle_topic_completion(
    slug: str,
    payload: SyllabusCompleteRequest,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    topic = db.query(SyllabusTopic).filter(SyllabusTopic.slug == slug).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Syllabus topic not found.")

    progress = _get_or_create_progress(db, current_student.id, topic.id)
    progress.is_completed = payload.completed
    progress.completed_at = _utcnow() if payload.completed else None
    db.commit()
    db.refresh(progress)

    q_count = db.query(SyllabusQuestion).filter(SyllabusQuestion.topic_id == topic.id).count()
    return _build_topic_summary(topic, q_count, progress)


@router.post("/topics/{slug}/practice/submit", response_model=SyllabusPracticeResult)
def submit_topic_mcq(
    slug: str,
    payload: SyllabusPracticeSubmit,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    topic = db.query(SyllabusTopic).filter(SyllabusTopic.slug == slug).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Syllabus topic not found.")

    question = (
        db.query(SyllabusQuestion)
        .filter(
            SyllabusQuestion.id == payload.question_id,
            SyllabusQuestion.topic_id == topic.id,
        )
        .first()
    )
    if not question:
        raise HTTPException(status_code=404, detail="Practice question not found for this topic.")

    selected = payload.selected_answer.upper()
    is_correct = selected == question.correct_answer.upper()

    progress = _get_or_create_progress(db, current_student.id, topic.id)
    progress.mcqs_attempted += 1
    if is_correct:
        progress.mcqs_correct += 1
    progress.last_practiced_at = _utcnow()
    db.commit()
    db.refresh(progress)

    return SyllabusPracticeResult(
        question_id=question.id,
        selected_answer=selected,
        correct_answer=question.correct_answer.upper(),
        is_correct=is_correct,
        explanation=question.explanation or "",
        mcqs_attempted=progress.mcqs_attempted,
        mcqs_correct=progress.mcqs_correct,
        accuracy=_accuracy(progress.mcqs_correct, progress.mcqs_attempted),
        status=_topic_status(progress),
    )


@router.post("/mock-tests/start", response_model=SyllabusMockStartOut)
def start_mock_test(
    payload: SyllabusMockStartRequest,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    query = db.query(SyllabusQuestion, SyllabusTopic).join(
        SyllabusTopic, SyllabusQuestion.topic_id == SyllabusTopic.id
    )
    if payload.category and payload.category != "All":
        query = query.filter(SyllabusTopic.category == payload.category)
    if payload.difficulty and payload.difficulty != "All":
        query = query.filter(SyllabusQuestion.difficulty_level == payload.difficulty)

    pairs = query.all()
    if not pairs:
        raise HTTPException(
            status_code=404,
            detail="No questions match the selected mock test filters. Try selecting 'All' difficulty.",
        )

    random.shuffle(pairs)
    chosen = pairs[: payload.question_count]
    total = len(chosen)

    if payload.category == "All":
        title = f"Full Aptitude Mock Test ({total} Qs)"
    else:
        title = f"{payload.category} Mock Test ({total} Qs)"

    # 75 seconds per question, minimum 5 minutes
    duration_seconds = max(300, total * 75)

    return SyllabusMockStartOut(
        title=title,
        category=payload.category,
        difficulty=payload.difficulty,
        total_questions=total,
        duration_seconds=duration_seconds,
        questions=[_question_to_out(q, t) for q, t in chosen],
    )


@router.post("/mock-tests/submit", response_model=SyllabusMockTestResult)
def submit_mock_test(
    payload: SyllabusMockSubmitRequest,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    if not payload.answers:
        raise HTTPException(status_code=400, detail="Cannot submit an empty mock test.")

    q_ids = [a.question_id for a in payload.answers]
    rows = (
        db.query(SyllabusQuestion, SyllabusTopic)
        .join(SyllabusTopic, SyllabusQuestion.topic_id == SyllabusTopic.id)
        .filter(SyllabusQuestion.id.in_(q_ids))
        .all()
    )
    lookup = {q.id: (q, t) for q, t in rows}

    if not lookup:
        raise HTTPException(status_code=400, detail="No valid questions found in submission.")

    answers_detail: List[dict] = []
    cat_stats: dict[str, dict] = defaultdict(lambda: {"total": 0, "attempted": 0, "correct": 0})
    topic_stats: dict[str, dict] = {}
    correct_count = 0
    total_valid = 0
    now = _utcnow()

    progress_cache: dict[int, SyllabusProgress] = {}

    for item in payload.answers:
        pair = lookup.get(item.question_id)
        if not pair:
            continue
        q, topic = pair
        total_valid += 1

        selected = (item.selected_answer or "").strip().upper() or None
        is_correct = bool(selected) and selected == q.correct_answer.upper()
        if is_correct:
            correct_count += 1

        # Category breakdown
        c = cat_stats[topic.category]
        c["total"] += 1
        if selected:
            c["attempted"] += 1
        if is_correct:
            c["correct"] += 1

        # Topic breakdown
        if topic.slug not in topic_stats:
            topic_stats[topic.slug] = {
                "name": topic.title,
                "slug": topic.slug,
                "category": topic.category,
                "total": 0,
                "attempted": 0,
                "correct": 0,
            }
        ts = topic_stats[topic.slug]
        ts["total"] += 1
        if selected:
            ts["attempted"] += 1
        if is_correct:
            ts["correct"] += 1

        # Update SyllabusProgress for attempted questions
        if selected:
            prog = progress_cache.get(topic.id)
            if prog is None:
                prog = _get_or_create_progress(db, current_student.id, topic.id)
                progress_cache[topic.id] = prog
            prog.mcqs_attempted += 1
            if is_correct:
                prog.mcqs_correct += 1
            prog.last_practiced_at = now

        answers_detail.append(
            {
                "question_id": q.id,
                "topic_slug": topic.slug,
                "topic_title": topic.title,
                "category": topic.category,
                "difficulty_level": q.difficulty_level,
                "question": q.question,
                "option_a": q.option_a,
                "option_b": q.option_b,
                "option_c": q.option_c,
                "option_d": q.option_d,
                "selected_answer": selected,
                "correct_answer": q.correct_answer.upper(),
                "is_correct": is_correct,
                "explanation": q.explanation or "",
            }
        )

    for v in cat_stats.values():
        v["accuracy"] = _accuracy(v["correct"], v["total"])
    for v in topic_stats.values():
        v["accuracy"] = _accuracy(v["correct"], v["total"])

    score_percent = round((correct_count / total_valid) * 100, 1) if total_valid else 0.0

    record = SyllabusMockTest(
        student_id=current_student.id,
        title=payload.title.strip() or "Aptitude Mock Test",
        category=payload.category or "All",
        total_questions=total_valid,
        correct_count=correct_count,
        score_percent=score_percent,
        time_taken_seconds=max(0, payload.time_taken_seconds),
        category_breakdown=json.dumps(dict(cat_stats)),
        topic_breakdown=json.dumps(topic_stats),
        answers_detail=json.dumps(answers_detail),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return _build_mock_result_from_record(record)


@router.get("/mock-tests/history", response_model=List[SyllabusMockHistoryItem])
def get_mock_test_history(
    limit: int = Query(default=20, ge=1, le=50),
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(SyllabusMockTest)
        .filter(SyllabusMockTest.student_id == current_student.id)
        .order_by(SyllabusMockTest.created_at.desc(), SyllabusMockTest.id.desc())
        .limit(limit)
        .all()
    )
    return [
        SyllabusMockHistoryItem(
            id=r.id,
            title=r.title,
            category=r.category,
            total_questions=r.total_questions,
            correct_count=r.correct_count,
            score_percent=r.score_percent,
            time_taken_seconds=r.time_taken_seconds,
            verdict=_verdict(r.score_percent),
            created_at=r.created_at,
        )
        for r in rows
    ]


@router.get("/mock-tests/{test_id}", response_model=SyllabusMockTestResult)
def get_mock_test_detail(
    test_id: int,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    record = (
        db.query(SyllabusMockTest)
        .filter(
            SyllabusMockTest.id == test_id,
            SyllabusMockTest.student_id == current_student.id,
        )
        .first()
    )
    if not record:
        raise HTTPException(status_code=404, detail="Mock test record not found.")
    return _build_mock_result_from_record(record)
