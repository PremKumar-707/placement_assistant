import os
import json

base = "C:/Users/LENOVO/Documents/prem/placement_assistant-"

# Create directories
dirs = [
    f"{base}/backend",
    f"{base}/backend/app",
    f"{base}/backend/app/routes",
    f"{base}/backend/migrations",
    f"{base}/client/src/components",
    f"{base}/client/src/pages",
    f"{base}/client/src/api",
    f"{base}/client/public"
]

for d in dirs:
    os.makedirs(d, exist_ok=True)

# Create backend/app/__init__.py
with open(f"{base}/backend/app/__init__.py", "w") as f:
    f.write("# AI-Based Placement Training App - FastAPI Backend\n")

# Create backend/app/database.py
with open(f"{base}/backend/app/database.py", "w") as f:
    f.write('''# AI-Based Placement Training App - Database Configuration

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:@localhost/placement_training"

engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
''')

# Create backend/app/main.py
with open(f"{base}/backend/app/main.py", "w") as f:
    f.write('''from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import get_db
from app.routes import include_routes

app = FastAPI(
    title="AI-Based Placement Training App",
    description="Backend API for AI-Based Placement Training App",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

include_routes(app)

@app.get("/")
def root():
    return {"message": "Welcome to AI-Based Placement Training App"}
''')

# Create backend/app/schemas.py
with open(f"{base}/backend/app/schemas.py", "w") as f:
    f.write('''from pydantic import BaseModel, Field
from typing import Optional, List

class Student(BaseModel):
    id: int
    name: str
    email: str
    password: str
    created_at: Optional[str] = None
    class Config:
        from_attributes = True

class AptitudeQuestion(BaseModel):
    id: int
    question: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_answer: str
    difficulty_level: str
    topic: str
    class Config:
        from_attributes = True

class AptitudeScore(BaseModel):
    id: int
    student_id: int
    question_id: int
    is_correct: bool
    time_taken: Optional[int] = None
    class Config:
        from_attributes = True

class GDTopic(BaseModel):
    id: int
    topic: str
    description: str
    class Config:
        from_attributes = True

class GDFeedback(BaseModel):
    id: int
    student_id: int
    topic_id: int
    communication: float
    fluency: float
    grammar: float
    vocabulary: float
    confidence: float
    content_relevance: float
    participation: float
    total_score: float
    class Config:
        from_attributes = True

class ProgrammingQuestion(BaseModel):
    id: int
    problem_statement: str
    difficulty_level: str
    language: str
    test_cases: Optional[List[str]] = None
    class Config:
        from_attributes = True

class CodingResult(BaseModel):
    id: int
    student_id: int
    question_id: int
    code: str
    passed: bool
    execution_time: float
    memory_usage: int
    class Config:
        from_attributes = True

class HRQuestion(BaseModel):
    id: int
    question: str
    category: str
    class Config:
        from_attributes = True

class InterviewResult(BaseModel):
    id: int
    student_id: int
    question_id: int
    answer: str
    feedback: str
    score: float
    class Config:
        from_attributes = True
''')

print("Backend files created successfully!")