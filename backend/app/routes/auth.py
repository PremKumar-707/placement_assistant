# AI-Based Placement Training App - Auth & Dashboard Routes

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.ai_service import generate_recommendations
from app.database import get_db
from app.models import (
    AptitudeQuestion,
    AptitudeScore,
    CodingResult,
    GDFeedback,
    GDTopic,
    HRQuestion,
    InterviewResult,
    ProgrammingQuestion,
    Student,
)
from app.schemas import (
    AuthResponse,
    DashboardOut,
    ModuleSummary,
    RecentActivity,
    StudentLogin,
    StudentOut,
    StudentRegister,
)
from app.security import create_access_token, get_current_student, hash_password, verify_password

router = APIRouter()


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(payload: StudentRegister, db: Session = Depends(get_db)):
    existing = db.query(Student).filter(Student.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="An account with this email already exists.")

    student = Student(
        name=payload.name.strip(),
        email=payload.email,
        password_hash=hash_password(payload.password),
        target_role=payload.target_role.strip() or "Software Engineer",
    )
    db.add(student)
    db.commit()
    db.refresh(student)

    token = create_access_token(student.id, student.email)
    return AuthResponse(access_token=token, student=StudentOut.model_validate(student))


@router.post("/login", response_model=AuthResponse)
def login(payload: StudentLogin, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.email == payload.email).first()
    if not student or not verify_password(payload.password, student.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    token = create_access_token(student.id, student.email)
    return AuthResponse(access_token=token, student=StudentOut.model_validate(student))


@router.get("/me", response_model=StudentOut)
def get_me(current_student: Student = Depends(get_current_student)):
    return StudentOut.model_validate(current_student)


@router.get("/dashboard", response_model=DashboardOut)
def get_dashboard(
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    sid = current_student.id

    # Aptitude
    apt_total_q = db.query(AptitudeQuestion).count()
    apt_rows = db.query(AptitudeScore).filter(AptitudeScore.student_id == sid).all()
    apt_attempted = len(apt_rows)
    apt_correct = sum(1 for r in apt_rows if r.is_correct)
    apt_score = round((apt_correct / apt_attempted) * 100, 1) if apt_attempted else 0.0
    apt_unique = len({r.question_id for r in apt_rows})

    # GD
    gd_total_t = db.query(GDTopic).count()
    gd_rows = db.query(GDFeedback).filter(GDFeedback.student_id == sid).all()
    gd_score = round(sum(r.total_score for r in gd_rows) / len(gd_rows), 1) if gd_rows else 0.0
    gd_unique = len({r.topic_id for r in gd_rows})

    # Programming
    prog_total_q = db.query(ProgrammingQuestion).count()
    prog_rows = db.query(CodingResult).filter(CodingResult.student_id == sid).all()
    solved_ids = {r.question_id for r in prog_rows if r.passed}
    prog_score = round((len(solved_ids) / prog_total_q) * 100, 1) if prog_total_q else 0.0

    # HR
    hr_total_q = db.query(HRQuestion).count()
    hr_rows = db.query(InterviewResult).filter(InterviewResult.student_id == sid).all()
    hr_score = round(sum(r.score for r in hr_rows) / len(hr_rows), 1) if hr_rows else 0.0
    hr_unique = len({r.question_id for r in hr_rows})

    def _status(score: float, count: int) -> str:
        if count == 0:
            return "Not Started"
        if score >= 80:
            return "Strong"
        if score >= 55:
            return "In Progress"
        return "Needs Focus"

    modules = [
        ModuleSummary(
            key="aptitude",
            title="Aptitude Test",
            score=apt_score,
            completed=apt_unique,
            total=apt_total_q,
            status=_status(apt_score, apt_attempted),
        ),
        ModuleSummary(
            key="gd",
            title="Group Discussion",
            score=gd_score,
            completed=gd_unique,
            total=gd_total_t,
            status=_status(gd_score, len(gd_rows)),
        ),
        ModuleSummary(
            key="programming",
            title="Programming Lab",
            score=prog_score,
            completed=len(solved_ids),
            total=prog_total_q,
            status=_status(prog_score, len(prog_rows)),
        ),
        ModuleSummary(
            key="hr",
            title="HR Interview",
            score=hr_score,
            completed=hr_unique,
            total=hr_total_q,
            status=_status(hr_score, len(hr_rows)),
        ),
    ]

    active_scores = [m.score for m in modules if m.status != "Not Started"]
    readiness_score = round(sum(active_scores) / 4, 1) if active_scores else 0.0

    # Build recent activity
    def _ts(dt) -> float:
        return dt.timestamp() if dt else 0.0

    activities: list[RecentActivity] = []
    for r in sorted(apt_rows, key=lambda x: _ts(x.created_at), reverse=True)[:3]:
        q = r.question
        activities.append(RecentActivity(
            module="Aptitude",
            title=q.topic if q else f"Question #{r.question_id}",
            score_label="Correct" if r.is_correct else "Incorrect",
            timestamp=r.created_at,
        ))
    for r in sorted(gd_rows, key=lambda x: _ts(x.created_at), reverse=True)[:3]:
        t = r.topic
        activities.append(RecentActivity(
            module="GD",
            title=t.topic[:48] if t else f"Topic #{r.topic_id}",
            score_label=f"{r.total_score}/100",
            timestamp=r.created_at,
        ))
    for r in sorted(prog_rows, key=lambda x: _ts(x.created_at), reverse=True)[:3]:
        q = r.question
        activities.append(RecentActivity(
            module="Coding",
            title=q.title if q else f"Problem #{r.question_id}",
            score_label=f"{r.passed_count}/{r.total_count} passed",
            timestamp=r.created_at,
        ))
    for r in sorted(hr_rows, key=lambda x: _ts(x.created_at), reverse=True)[:3]:
        q = r.question
        activities.append(RecentActivity(
            module="HR",
            title=(q.category + " Question") if q else f"Question #{r.question_id}",
            score_label=f"{r.score}/100",
            timestamp=r.created_at,
        ))

    activities.sort(key=lambda a: _ts(a.timestamp), reverse=True)

    recommendations = generate_recommendations({
        "aptitude": apt_score,
        "gd": gd_score,
        "programming": prog_score,
        "hr": hr_score,
    })

    return DashboardOut(
        student=StudentOut.model_validate(current_student),
        readiness_score=readiness_score,
        total_sessions=apt_attempted + len(gd_rows) + len(prog_rows) + len(hr_rows),
        modules=modules,
        recent_activity=activities[:8],
        recommendations=recommendations,
    )
