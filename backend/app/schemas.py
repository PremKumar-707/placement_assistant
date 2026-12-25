# AI-Based Placement Training App - Pydantic Schemas

from datetime import datetime
from typing import Any, List, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator
import re

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# --- Auth & Student ---

class StudentRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)
    target_role: str = Field(default="Software Engineer", max_length=120)

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        v = v.strip().lower()
        if not EMAIL_REGEX.match(v):
            raise ValueError("Invalid email address")
        return v


class StudentLogin(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        return v.strip().lower()


class StudentOut(BaseModel):
    id: int
    name: str
    email: str
    target_role: str
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    student: StudentOut


# --- Aptitude ---

class AptitudeQuestionOut(BaseModel):
    id: int
    question: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    difficulty_level: str
    topic: str

    model_config = ConfigDict(from_attributes=True)


class AptitudeAnswerSubmit(BaseModel):
    question_id: int
    selected_answer: str = Field(..., pattern="^[A-Da-d]$")
    time_taken: Optional[int] = Field(default=None, ge=0)


class AptitudeAnswerResult(BaseModel):
    id: int
    question_id: int
    selected_answer: str
    correct_answer: str
    is_correct: bool
    explanation: str
    time_taken: Optional[int] = None


class AptitudeBatchSubmit(BaseModel):
    answers: List[AptitudeAnswerSubmit]


class AptitudeBatchResult(BaseModel):
    total: int
    correct: int
    accuracy: float
    results: List[AptitudeAnswerResult]


class AptitudeHistoryItem(BaseModel):
    id: int
    question_id: int
    question: str
    topic: str
    difficulty_level: str
    selected_answer: str
    correct_answer: str
    is_correct: bool
    time_taken: Optional[int] = None
    created_at: Optional[datetime] = None


class AptitudeStats(BaseModel):
    total_attempted: int
    total_correct: int
    accuracy: float
    avg_time_seconds: float
    by_topic: List[dict[str, Any]]


# --- Group Discussion ---

class GDTopicOut(BaseModel):
    id: int
    topic: str
    description: str
    category: str
    difficulty_level: str
    key_points: List[str] = []


class GDSubmitRequest(BaseModel):
    topic_id: int
    transcript: str = Field(..., min_length=20, max_length=10000)


class GDFeedbackOut(BaseModel):
    id: int
    student_id: int
    topic_id: int
    topic_title: str = ""
    transcript: str
    communication: float
    fluency: float
    grammar: float
    vocabulary: float
    confidence: float
    content_relevance: float
    participation: float
    total_score: float
    strengths: List[str] = []
    improvements: List[str] = []
    summary: str = ""
    created_at: Optional[datetime] = None


class GDStats(BaseModel):
    total_sessions: int
    avg_score: float
    best_score: float
    averages: dict[str, float]


# --- Programming ---

class TestCasePreview(BaseModel):
    label: str
    input: Any
    expected: Any


class ProgrammingQuestionOut(BaseModel):
    id: int
    title: str
    problem_statement: str
    difficulty_level: str
    language: str
    function_name: str
    starter_code: str
    test_cases: List[TestCasePreview] = []
    hints: List[str] = []


class CodeRunRequest(BaseModel):
    question_id: int
    code: str = Field(..., min_length=1, max_length=20000)
    language: str = "python"


class TestCaseResult(BaseModel):
    label: str
    input: Any
    expected: Any
    actual: Any = None
    passed: bool
    error: Optional[str] = None


class CodingResultOut(BaseModel):
    id: Optional[int] = None
    question_id: int
    question_title: str = ""
    code: str
    language: str
    passed: bool
    passed_count: int
    total_count: int
    test_results: List[TestCaseResult] = []
    error_message: Optional[str] = None
    execution_time: float
    memory_usage: int
    created_at: Optional[datetime] = None


class ProgrammingStats(BaseModel):
    total_submissions: int
    solved_count: int
    total_questions: int
    pass_rate: float
    solved_ids: List[int] = []


# --- HR Interview ---

class HRQuestionOut(BaseModel):
    id: int
    question: str
    category: str
    difficulty_level: str
    sample_tips: str

    model_config = ConfigDict(from_attributes=True)


class HRSubmitRequest(BaseModel):
    question_id: int
    answer: str = Field(..., min_length=15, max_length=10000)


class InterviewResultOut(BaseModel):
    id: int
    student_id: int
    question_id: int
    question_text: str = ""
    category: str = ""
    answer: str
    feedback: str
    strengths: List[str] = []
    improvements: List[str] = []
    score: float
    created_at: Optional[datetime] = None


class HRStats(BaseModel):
    total_answers: int
    avg_score: float
    best_score: float
    categories_practiced: int


# --- Dashboard ---

class ModuleSummary(BaseModel):
    key: str
    title: str
    score: float
    completed: int
    total: int
    status: str


class RecentActivity(BaseModel):
    module: str
    title: str
    score_label: str
    timestamp: Optional[datetime] = None


class DashboardOut(BaseModel):
    student: StudentOut
    readiness_score: float
    total_sessions: int
    modules: List[ModuleSummary]
    recent_activity: List[RecentActivity]
    recommendations: List[str]
