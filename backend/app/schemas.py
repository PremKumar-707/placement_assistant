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


class InterviewQuestionOut(BaseModel):
    id: int
    question: str
    category: str
    difficulty_level: str = "Medium"

    model_config = ConfigDict(from_attributes=True)


class InterviewAnswerSubmit(BaseModel):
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


class InterviewResumeOut(BaseModel):
    id: int
    student_id: int
    original_filename: str
    file_path: str
    parsed_text: Optional[str] = None
    skills_extracted: List[str] = []
    experience_extracted: List[str] = []
    projects_extracted: List[str] = []
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class InterviewEvaluationOut(BaseModel):
    id: int
    session_id: int
    participant_name: str
    overall_score: Optional[float] = None
    communication: Optional[float] = None
    answer_relevance: Optional[float] = None
    fluency: Optional[float] = None
    logical_thinking: Optional[float] = None
    problem_solving: Optional[float] = None
    professionalism: Optional[float] = None
    answer_structure: Optional[float] = None
    has_speech_data: bool = False
    strengths: List[str] = []
    improvements: List[str] = []
    evidence_quotes: List[str] = []
    rubric_breakdown: List[str] = []
    summary: str = ""

    model_config = ConfigDict(from_attributes=True)


class HRStats(BaseModel):
    total_answers: int
    avg_score: float
    best_score: float
    categories_practiced: int


class InterviewSessionCreate(BaseModel):
    job_role: str = Field(..., max_length=120)
    experience_level: str = Field(..., max_length=50)
    difficulty_level: str = Field(..., max_length=30)
    duration_minutes: int = Field(..., ge=1, le=180)
    language: str = Field(..., max_length=50)
    avatar_id: str = Field(..., max_length=100)
    voice_id: str = Field(..., max_length=100)
    resume_content: Optional[str] = Field(default=None, max_length=5000)


class InterviewSessionOut(BaseModel):
    id: int
    student_id: int
    job_role: str
    experience_level: str
    difficulty_level: str
    duration_minutes: int
    language: str
    avatar_id: str
    voice_id: str
    resume_content: Optional[str] = None
    status: str
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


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


# --- Aptitude Study Syllabus ---

class SyllabusFormula(BaseModel):
    label: str
    expression: str
    note: str = ""


class SyllabusWorkedExample(BaseModel):
    problem: str
    steps: List[str]
    answer: str


class SyllabusQuestionOut(BaseModel):
    id: int
    topic_id: int
    topic_slug: str = ""
    topic_title: str = ""
    category: str = ""
    question: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    difficulty_level: str


class SyllabusTopicSummary(BaseModel):
    id: int
    slug: str
    title: str
    category: str
    description: str
    difficulty_level: str
    estimated_minutes: int
    order_index: int
    question_count: int
    is_completed: bool = False
    completed_at: Optional[datetime] = None
    mcqs_attempted: int = 0
    mcqs_correct: int = 0
    accuracy: float = 0.0
    status: str = "not_started"  # not_started | in_progress | completed
    key_concepts: List[str] = []


class SyllabusTopicDetail(SyllabusTopicSummary):
    overview: str
    formulas: List[SyllabusFormula] = []
    worked_examples: List[SyllabusWorkedExample] = []
    tips: List[str] = []
    questions: List[SyllabusQuestionOut] = []


class SyllabusCategorySummary(BaseModel):
    name: str
    description: str
    total_topics: int
    completed_topics: int
    in_progress_topics: int
    total_questions: int
    mcqs_attempted: int
    mcqs_correct: int
    accuracy: float
    progress_percent: float
    topics: List[SyllabusTopicSummary]


class SyllabusOverviewStats(BaseModel):
    total_topics: int
    completed_topics: int
    in_progress_topics: int
    completion_percent: float
    total_questions: int
    mcqs_attempted: int
    mcqs_correct: int
    mcq_accuracy: float
    mock_tests_taken: int
    avg_mock_score: float
    best_mock_score: float


class SyllabusOverviewOut(BaseModel):
    stats: SyllabusOverviewStats
    categories: List[SyllabusCategorySummary]


class SyllabusCompleteRequest(BaseModel):
    completed: bool = True


class SyllabusPracticeSubmit(BaseModel):
    question_id: int
    selected_answer: str = Field(..., pattern="^[A-Da-d]$")


class SyllabusPracticeResult(BaseModel):
    question_id: int
    selected_answer: str
    correct_answer: str
    is_correct: bool
    explanation: str
    mcqs_attempted: int
    mcqs_correct: int
    accuracy: float
    status: str


class SyllabusMockStartRequest(BaseModel):
    category: str = "All"
    difficulty: str = "All"
    question_count: int = Field(default=10, ge=5, le=40)


class SyllabusMockStartOut(BaseModel):
    title: str
    category: str
    difficulty: str
    total_questions: int
    duration_seconds: int
    questions: List[SyllabusQuestionOut]


class SyllabusMockAnswerItem(BaseModel):
    question_id: int
    selected_answer: Optional[str] = None  # None / "" means skipped


class SyllabusMockSubmitRequest(BaseModel):
    title: str = "Aptitude Mock Test"
    category: str = "All"
    time_taken_seconds: int = Field(default=0, ge=0)
    answers: List[SyllabusMockAnswerItem]


class SyllabusMockAnswerReview(BaseModel):
    question_id: int
    topic_slug: str
    topic_title: str
    category: str
    difficulty_level: str
    question: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    selected_answer: Optional[str] = None
    correct_answer: str
    is_correct: bool
    explanation: str


class SyllabusMockBreakdownItem(BaseModel):
    name: str
    slug: Optional[str] = None
    category: Optional[str] = None
    total: int
    attempted: int
    correct: int
    accuracy: float


class SyllabusMockTestResult(BaseModel):
    id: int
    title: str
    category: str
    total_questions: int
    attempted_count: int
    correct_count: int
    incorrect_count: int
    skipped_count: int
    score_percent: float
    accuracy_percent: float
    time_taken_seconds: int
    avg_time_per_question: float
    verdict: str
    category_breakdown: List[SyllabusMockBreakdownItem]
    topic_breakdown: List[SyllabusMockBreakdownItem]
    strong_topics: List[str]
    weak_topics: List[str]
    answers_detail: List[SyllabusMockAnswerReview]
    created_at: Optional[datetime] = None


class SyllabusMockHistoryItem(BaseModel):
    id: int
    title: str
    category: str
    total_questions: int
    correct_count: int
    score_percent: float
    time_taken_seconds: int
    verdict: str
    created_at: Optional[datetime] = None


# --- AI-Powered Real-Time Visual Group Discussion ---

class VisualGDPersonaOut(BaseModel):
    id: str
    name: str
    role: str
    title: str
    personality: str
    stance_style: str
    avatar_url: str
    accent_color: str
    voice_gender: str
    voice_pitch: float
    voice_rate: float
    voice_lang_hints: List[str] = []


class VisualGDTranscriptOut(BaseModel):
    id: int
    speaker_id: str
    speaker_name: str
    speaker_role: str
    content: str
    intent_tag: str = "contribution"
    duration_seconds: float = 0.0
    relevance_score: float = 0.0
    created_at: Optional[datetime] = None


class VisualGDCreateRoomRequest(BaseModel):
    topic_id: Optional[int] = None
    custom_topic: Optional[str] = Field(default=None, max_length=255)
    custom_description: Optional[str] = Field(default="", max_length=1000)
    target_duration_minutes: int = Field(default=10, ge=3, le=30)
    max_participants: int = Field(default=8, ge=4, le=8)
    display_name: Optional[str] = Field(default=None, max_length=120)


class VisualGDJoinRoomRequest(BaseModel):
    display_name: Optional[str] = Field(default=None, max_length=120)
    is_muted: bool = False
    camera_on: bool = True


class VisualGDParticipantOut(BaseModel):
    peer_id: str
    student_id: Optional[int] = None
    display_name: str
    is_host: bool
    is_muted: bool
    camera_on: bool
    is_speaking: bool
    speaking_seconds: float
    turn_count: int


class VisualGDRoomOut(BaseModel):
    room_code: str
    topic_title: str
    topic_description: str
    category: str
    key_points: List[str] = []
    status: str
    max_participants: int
    target_duration_seconds: int
    host_student_id: int
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    participants: List[VisualGDParticipantOut] = []
    transcripts: List[VisualGDTranscriptOut] = []
    your_peer_id: Optional[str] = None


class VisualGDSignalMessage(BaseModel):
    from_peer_id: str
    to_peer_id: Optional[str] = None
    signal_type: str  # offer | answer | ice-candidate | peer-joined | peer-left | state-changed
    payload: dict[str, Any] = {}


class VisualGDSignalSendRequest(BaseModel):
    from_peer_id: str
    to_peer_id: str
    signal_type: str
    payload: dict[str, Any] = {}


class VisualGDHeartbeatRequest(BaseModel):
    peer_id: str
    is_muted: bool = False
    camera_on: bool = True
    is_speaking: bool = False
    speaking_delta_seconds: float = Field(default=0.0, ge=0.0, le=10.0)


class VisualGDHeartbeatOut(BaseModel):
    room: VisualGDRoomOut
    signals: List[VisualGDSignalMessage] = []


class VisualGDAddTranscriptRequest(BaseModel):
    peer_id: str
    content: str = Field(..., min_length=2, max_length=3000)
    duration_seconds: float = Field(default=0.0, ge=0.0, le=300.0)


class VisualGDVirtualStartRequest(BaseModel):
    topic_id: Optional[int] = None
    custom_topic: Optional[str] = Field(default=None, max_length=255)
    custom_description: Optional[str] = Field(default="", max_length=1000)
    target_duration_minutes: int = Field(default=8, ge=3, le=20)


class VisualGDVirtualSessionOut(BaseModel):
    id: int
    topic_title: str
    topic_description: str
    category: str
    key_points: List[str] = []
    status: str
    target_duration_seconds: int
    speaking_seconds: float
    user_turns: int
    total_turns: int
    current_phase: str
    personas: List[VisualGDPersonaOut] = []
    transcripts: List[VisualGDTranscriptOut] = []
    created_at: Optional[datetime] = None


class VisualGDUserTurnRequest(BaseModel):
    content: str = Field(..., min_length=2, max_length=3000)
    duration_seconds: float = Field(default=0.0, ge=0.0, le=300.0)


class VisualGDTurnResponse(BaseModel):
    user_transcript: Optional[VisualGDTranscriptOut] = None
    ai_transcript: Optional[VisualGDTranscriptOut] = None
    ai_persona_id: Optional[str] = None
    current_phase: str
    prompt_user: bool = False
    speaking_seconds: float
    user_turns: int
    total_turns: int
    discussion_progress: float


class VisualGDEvidenceQuote(BaseModel):
    category: str
    quote: str
    note: str


class VisualGDRubricItem(BaseModel):
    category: str
    score: Optional[float] = None
    max_score: int
    rationale: str


class VisualGDEvaluationOut(BaseModel):
    id: int
    mode: str
    room_id: Optional[int] = None
    virtual_session_id: Optional[int] = None
    participant_name: str
    topic_title: str
    has_speech_data: bool
    overall_score: Optional[float] = None
    communication: Optional[float] = None
    content_quality: Optional[float] = None
    fluency: Optional[float] = None
    logical_thinking: Optional[float] = None
    team_participation: Optional[float] = None
    listening_skills: Optional[float] = None
    speaking_duration_seconds: float
    contribution_count: int
    word_count: int
    relevant_contributions: int
    repeated_arguments: int
    avg_relevance_score: Optional[float] = None
    strengths: List[str] = []
    weaknesses: List[str] = []
    communication_feedback: str = ""
    improvement_suggestions: List[str] = []
    recommendations: List[str] = []
    evidence_quotes: List[VisualGDEvidenceQuote] = []
    rubric_breakdown: List[VisualGDRubricItem] = []
    summary: str = ""
    created_at: Optional[datetime] = None


class VisualGDAnalyticsOut(BaseModel):
    total_evaluations: int
    evaluated_with_speech: int
    avg_overall: float
    best_overall: float
    total_speaking_seconds: float
    total_contributions: int
    category_averages: dict[str, float]
    trend: List[dict[str, Any]] = []
    recent_evaluations: List[VisualGDEvaluationOut] = []
