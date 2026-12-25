# AI-Based Placement Training App - SQLAlchemy ORM Models

from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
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
