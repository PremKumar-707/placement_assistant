# AI-Based Placement Training App - SQLAlchemy ORM Models

from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    target_role = Column(String(120), default="Software Engineer")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    aptitude_scores = relationship("AptitudeScore", back_populates="student", cascade="all, delete-orphan")
    gd_feedbacks = relationship("GDFeedback", back_populates="student", cascade="all, delete-orphan")
    coding_results = relationship("CodingResult", back_populates="student", cascade="all, delete-orphan")
    interview_results = relationship("InterviewResult", back_populates="student", cascade="all, delete-orphan")
    syllabus_progress = relationship("SyllabusProgress", back_populates="student", cascade="all, delete-orphan")
    syllabus_mock_tests = relationship("SyllabusMockTest", back_populates="student", cascade="all, delete-orphan")


class AptitudeQuestion(Base):
    __tablename__ = "aptitude_questions"

    id = Column(Integer, primary_key=True, index=True)
    question = Column(Text, nullable=False)
    option_a = Column(String(500), nullable=False)
    option_b = Column(String(500), nullable=False)
    option_c = Column(String(500), nullable=False)
    option_d = Column(String(500), nullable=False)
    correct_answer = Column(String(1), nullable=False)  # A, B, C, or D
    explanation = Column(Text, default="")
    difficulty_level = Column(String(30), nullable=False, index=True)  # Easy, Medium, Hard
    topic = Column(String(80), nullable=False, index=True)

    scores = relationship("AptitudeScore", back_populates="question", cascade="all, delete-orphan")


class AptitudeScore(Base):
    __tablename__ = "aptitude_scores"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    question_id = Column(Integer, ForeignKey("aptitude_questions.id"), nullable=False, index=True)
    selected_answer = Column(String(1), nullable=False)
    is_correct = Column(Boolean, nullable=False)
    time_taken = Column(Integer, nullable=True)  # seconds
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("Student", back_populates="aptitude_scores")
    question = relationship("AptitudeQuestion", back_populates="scores")


class GDTopic(Base):
    __tablename__ = "gd_topics"

    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(80), default="General")
    difficulty_level = Column(String(30), default="Medium")
    key_points = Column(Text, default="[]")  # JSON list of strings

    feedbacks = relationship("GDFeedback", back_populates="topic", cascade="all, delete-orphan")


class GDFeedback(Base):
    __tablename__ = "gd_feedback"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    topic_id = Column(Integer, ForeignKey("gd_topics.id"), nullable=False, index=True)
    transcript = Column(Text, nullable=False)
    communication = Column(Float, nullable=False)
    fluency = Column(Float, nullable=False)
    grammar = Column(Float, nullable=False)
    vocabulary = Column(Float, nullable=False)
    confidence = Column(Float, nullable=False)
    content_relevance = Column(Float, nullable=False)
    participation = Column(Float, nullable=False)
    total_score = Column(Float, nullable=False)
    strengths = Column(Text, default="[]")  # JSON list
    improvements = Column(Text, default="[]")  # JSON list
    summary = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("Student", back_populates="gd_feedbacks")
    topic = relationship("GDTopic", back_populates="feedbacks")


class ProgrammingQuestion(Base):
    __tablename__ = "programming_questions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    problem_statement = Column(Text, nullable=False)
    difficulty_level = Column(String(30), nullable=False, index=True)
    language = Column(String(40), default="python")
    function_name = Column(String(100), nullable=False)
    starter_code = Column(Text, nullable=False)
    test_cases = Column(Text, default="[]")  # JSON list of {"input": [...], "expected": ..., "label": ...}
    hints = Column(Text, default="[]")  # JSON list of strings

    results = relationship("CodingResult", back_populates="question", cascade="all, delete-orphan")


class CodingResult(Base):
    __tablename__ = "coding_results"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    question_id = Column(Integer, ForeignKey("programming_questions.id"), nullable=False, index=True)
    code = Column(Text, nullable=False)
    language = Column(String(40), default="python")
    passed = Column(Boolean, nullable=False)
    passed_count = Column(Integer, default=0)
    total_count = Column(Integer, default=0)
    test_results = Column(Text, default="[]")  # JSON list of test outcomes
    error_message = Column(Text, nullable=True)
    execution_time = Column(Float, default=0.0)  # milliseconds
    memory_usage = Column(Integer, default=0)  # KB
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("Student", back_populates="coding_results")
    question = relationship("ProgrammingQuestion", back_populates="results")


class HRQuestion(Base):
    __tablename__ = "hr_questions"

    id = Column(Integer, primary_key=True, index=True)
    question = Column(Text, nullable=False)
    category = Column(String(80), nullable=False, index=True)
    difficulty_level = Column(String(30), default="Medium")
    sample_tips = Column(Text, default="")

    results = relationship("InterviewResult", back_populates="question", cascade="all, delete-orphan")


class InterviewResult(Base):
    __tablename__ = "interview_results"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    question_id = Column(Integer, ForeignKey("hr_questions.id"), nullable=False, index=True)
    answer = Column(Text, nullable=False)
    feedback = Column(Text, nullable=False)
    strengths = Column(Text, default="[]")  # JSON list
    improvements = Column(Text, default="[]")  # JSON list
    score = Column(Float, nullable=False)  # 0 - 100
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("Student", back_populates="interview_results")
    question = relationship("HRQuestion", back_populates="results")


class SyllabusTopic(Base):
    __tablename__ = "syllabus_topics"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(100), unique=True, index=True, nullable=False)
    title = Column(String(120), nullable=False)
    category = Column(String(80), nullable=False, index=True)
    description = Column(Text, nullable=False)
    difficulty_level = Column(String(30), default="Medium", index=True)
    estimated_minutes = Column(Integer, default=20)
    order_index = Column(Integer, default=0)
    overview = Column(Text, nullable=False)
    key_concepts = Column(Text, default="[]")       # JSON list of strings
    formulas = Column(Text, default="[]")           # JSON list of {label, expression, note}
    worked_examples = Column(Text, default="[]")    # JSON list of {problem, steps, answer}
    tips = Column(Text, default="[]")               # JSON list of strings

    questions = relationship("SyllabusQuestion", back_populates="topic", cascade="all, delete-orphan")
    progress_records = relationship("SyllabusProgress", back_populates="topic", cascade="all, delete-orphan")


class SyllabusQuestion(Base):
    __tablename__ = "syllabus_questions"

    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, ForeignKey("syllabus_topics.id"), nullable=False, index=True)
    question = Column(Text, nullable=False)
    option_a = Column(String(500), nullable=False)
    option_b = Column(String(500), nullable=False)
    option_c = Column(String(500), nullable=False)
    option_d = Column(String(500), nullable=False)
    correct_answer = Column(String(1), nullable=False)  # A, B, C, or D
    explanation = Column(Text, default="")
    difficulty_level = Column(String(30), default="Medium", index=True)

    topic = relationship("SyllabusTopic", back_populates="questions")


class SyllabusProgress(Base):
    __tablename__ = "syllabus_progress"
    __table_args__ = (
        UniqueConstraint("student_id", "topic_id", name="uq_syllabus_progress_student_topic"),
    )

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    topic_id = Column(Integer, ForeignKey("syllabus_topics.id"), nullable=False, index=True)
    is_completed = Column(Boolean, default=False, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    mcqs_attempted = Column(Integer, default=0, nullable=False)
    mcqs_correct = Column(Integer, default=0, nullable=False)
    last_practiced_at = Column(DateTime(timezone=True), nullable=True)

    student = relationship("Student", back_populates="syllabus_progress")
    topic = relationship("SyllabusTopic", back_populates="progress_records")


class SyllabusMockTest(Base):
    __tablename__ = "syllabus_mock_tests"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    title = Column(String(180), nullable=False)
    category = Column(String(80), default="All", nullable=False)
    total_questions = Column(Integer, nullable=False)
    correct_count = Column(Integer, nullable=False)
    score_percent = Column(Float, nullable=False)
    time_taken_seconds = Column(Integer, default=0, nullable=False)
    category_breakdown = Column(Text, default="{}")   # JSON dict
    topic_breakdown = Column(Text, default="{}")      # JSON dict
    answers_detail = Column(Text, default="[]")       # JSON list
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("Student", back_populates="syllabus_mock_tests")


# --- HR Interview Simulator ---

class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    job_role = Column(String(120), nullable=False)
    experience_level = Column(String(50), nullable=False)
    difficulty_level = Column(String(30), default="Intermediate")
    duration_minutes = Column(Integer, nullable=False)
    language = Column(String(50), default="English")
    avatar_id = Column(String(100), nullable=False)
    voice_id = Column(String(100), nullable=False)
    resume_content = Column(Text, nullable=True)
    status = Column(String(30), default="setup")  # setup | in_progress | completed
    started_at = Column(DateTime(timezone=True), nullable=True)
    ended_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("Student", back_populates="interview_sessions")

    interview_transcripts = relationship(
        "InterviewTranscript", back_populates="session", cascade="all, delete-orphan"
    )
    interview_evaluations = relationship(
        "InterviewEvaluation", back_populates="session", cascade="all, delete-orphan"
    )
    interview_questions = relationship(
        "InterviewQuestion", back_populates="session", cascade="all, delete-orphan"
    )


class InterviewQuestion(Base):
    __tablename__ = "interview_questions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=False, index=True)
    question_text = Column(Text, nullable=False)
    category = Column(String(80), nullable=False)  # personal, strengths, behavioral, etc.
    difficulty_level = Column(String(30), default="Medium")
    order_index = Column(Integer, default=0)
    is_resume_based = Column(Boolean, default=False)

    session = relationship("InterviewSession", back_populates="interview_questions")


class InterviewTranscript(Base):
    __tablename__ = "interview_transcripts"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=False, index=True)
    speaker_id = Column(String(64), nullable=False)  # student_peer_id or ai_peer_id
    speaker_name = Column(String(120), nullable=False)
    speaker_role = Column(String(30), nullable=False)  # student | ai_interviewer
    content = Column(Text, nullable=False)
    intent_tag = Column(String(40), default="contribution")  # question | answer | followup
    duration_seconds = Column(Float, default=0.0, nullable=False)
    relevance_score = Column(Float, default=0.0, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    session = relationship("InterviewSession", back_populates="interview_transcripts")


class InterviewEvaluation(Base):
    __tablename__ = "interview_evaluations"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=False, index=True)
    participant_name = Column(String(120), nullable=False)
    overall_score = Column(Float, nullable=True)  # /100
    communication = Column(Float, nullable=True)  # /20
    answer_relevance = Column(Float, nullable=True)  # /20
    fluency = Column(Float, nullable=True)  # /15
    logical_thinking = Column(Float, nullable=True)  # /15
    problem_solving = Column(Float, nullable=True)  # /10
    professionalism = Column(Float, nullable=True)  # /10
    answer_structure = Column(Float, nullable=True)  # /10
    has_speech_data = Column(Boolean, default=False, nullable=False)
    strengths = Column(Text, default="[]")  # JSON list
    improvements = Column(Text, default="[]")  # JSON list
    evidence_quotes = Column(Text, default="[]")  # JSON list
    summary = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    session = relationship("InterviewSession", back_populates="interview_evaluations")


class InterviewResume(Base):
    __tablename__ = "interview_resumes"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    parsed_text = Column(Text, nullable=True)
    skills_extracted = Column(Text, default="[]")  # JSON list
    experience_extracted = Column(Text, default="[]")  # JSON list
    projects_extracted = Column(Text, default="[]")  # JSON list
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("Student", back_populates="interview_resumes")


# --- Extend Student model ---

Student.interview_sessions = relationship(
    "InterviewSession", back_populates="student", cascade="all, delete-orphan"
)
Student.interview_resumes = relationship(
    "InterviewResume", back_populates="student", cascade="all, delete-orphan"
)

# --- AI-Powered Real-Time Visual Group Discussion ---

class VisualGDRoom(Base):
    __tablename__ = "visual_gd_rooms"

    id = Column(Integer, primary_key=True, index=True)
    room_code = Column(String(12), unique=True, index=True, nullable=False)
    host_student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    topic_id = Column(Integer, ForeignKey("gd_topics.id"), nullable=True)
    topic_title = Column(String(255), nullable=False)
    topic_description = Column(Text, default="")
    category = Column(String(80), default="General")
    key_points = Column(Text, default="[]")  # JSON list
    status = Column(String(30), default="waiting", nullable=False)  # waiting | active | ended
    max_participants = Column(Integer, default=8, nullable=False)
    target_duration_seconds = Column(Integer, default=600, nullable=False)
    started_at = Column(DateTime(timezone=True), nullable=True)
    ended_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    participants = relationship("VisualGDParticipant", back_populates="room", cascade="all, delete-orphan")
    transcripts = relationship("VisualGDTranscript", back_populates="room", cascade="all, delete-orphan")


class VisualGDParticipant(Base):
    __tablename__ = "visual_gd_participants"

    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("visual_gd_rooms.id"), nullable=False, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=True, index=True)
    peer_id = Column(String(64), unique=True, index=True, nullable=False)
    display_name = Column(String(120), nullable=False)
    is_host = Column(Boolean, default=False, nullable=False)
    is_muted = Column(Boolean, default=False, nullable=False)
    camera_on = Column(Boolean, default=True, nullable=False)
    is_speaking = Column(Boolean, default=False, nullable=False)
    speaking_seconds = Column(Float, default=0.0, nullable=False)
    turn_count = Column(Integer, default=0, nullable=False)
    joined_at = Column(DateTime(timezone=True), default=utcnow)
    last_seen_at = Column(DateTime(timezone=True), default=utcnow)
    left_at = Column(DateTime(timezone=True), nullable=True)

    room = relationship("VisualGDRoom", back_populates="participants")


class VisualGDVirtualSession(Base):
    __tablename__ = "visual_gd_virtual_sessions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    topic_id = Column(Integer, ForeignKey("gd_topics.id"), nullable=True)
    topic_title = Column(String(255), nullable=False)
    topic_description = Column(Text, default="")
    category = Column(String(80), default="General")
    key_points = Column(Text, default="[]")  # JSON list
    status = Column(String(30), default="active", nullable=False)  # active | ended
    target_duration_seconds = Column(Integer, default=480, nullable=False)
    speaking_seconds = Column(Float, default=0.0, nullable=False)
    user_turns = Column(Integer, default=0, nullable=False)
    total_turns = Column(Integer, default=0, nullable=False)
    current_phase = Column(String(40), default="opening", nullable=False)
    conversation_memory = Column(Text, default="{}")  # JSON state
    created_at = Column(DateTime(timezone=True), default=utcnow)
    ended_at = Column(DateTime(timezone=True), nullable=True)

    transcripts = relationship("VisualGDTranscript", back_populates="virtual_session", cascade="all, delete-orphan")


class VisualGDTranscript(Base):
    __tablename__ = "visual_gd_transcripts"

    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("visual_gd_rooms.id"), nullable=True, index=True)
    virtual_session_id = Column(Integer, ForeignKey("visual_gd_virtual_sessions.id"), nullable=True, index=True)
    speaker_id = Column(String(64), nullable=False)
    speaker_name = Column(String(120), nullable=False)
    speaker_role = Column(String(30), nullable=False)  # human | user | ai | moderator
    content = Column(Text, nullable=False)
    intent_tag = Column(String(40), default="contribution")  # intro | agree | disagree | followup | counter | prompt | contribution
    duration_seconds = Column(Float, default=0.0, nullable=False)
    relevance_score = Column(Float, default=0.0, nullable=False)  # 0 - 100
    created_at = Column(DateTime(timezone=True), default=utcnow)

    room = relationship("VisualGDRoom", back_populates="transcripts")
    virtual_session = relationship("VisualGDVirtualSession", back_populates="transcripts")


class VisualGDEvaluation(Base):
    __tablename__ = "visual_gd_evaluations"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=True, index=True)
    mode = Column(String(30), nullable=False, index=True)  # human_video | ai_virtual
    room_id = Column(Integer, ForeignKey("visual_gd_rooms.id"), nullable=True, index=True)
    virtual_session_id = Column(Integer, ForeignKey("visual_gd_virtual_sessions.id"), nullable=True, index=True)
    participant_name = Column(String(120), nullable=False)
    topic_title = Column(String(255), nullable=False)
    has_speech_data = Column(Boolean, default=False, nullable=False)
    overall_score = Column(Float, nullable=True)          # /100 (None when no speech data)
    communication = Column(Float, nullable=True)          # /20
    content_quality = Column(Float, nullable=True)        # /20
    fluency = Column(Float, nullable=True)                # /20
    logical_thinking = Column(Float, nullable=True)       # /15
    team_participation = Column(Float, nullable=True)     # /15
    listening_skills = Column(Float, nullable=True)       # /10
    speaking_duration_seconds = Column(Float, default=0.0, nullable=False)
    contribution_count = Column(Integer, default=0, nullable=False)
    word_count = Column(Integer, default=0, nullable=False)
    relevant_contributions = Column(Integer, default=0, nullable=False)
    repeated_arguments = Column(Integer, default=0, nullable=False)
    avg_relevance_score = Column(Float, nullable=True)
    strengths = Column(Text, default="[]")
    weaknesses = Column(Text, default="[]")
    communication_feedback = Column(Text, default="")
    improvement_suggestions = Column(Text, default="[]")
    recommendations = Column(Text, default="[]")
    evidence_quotes = Column(Text, default="[]")          # JSON list of {category, quote, note}
    rubric_breakdown = Column(Text, default="[]")         # JSON list of {category, score, max_score, rationale}
    summary = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)
