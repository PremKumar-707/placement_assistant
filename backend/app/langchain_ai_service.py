# AI-Based Placement Training App - LangChain AI Evaluation Service
# Uses Google Gemini API via LangChain for HR/Interview evaluation

import os
import json
import re
from typing import Any, Dict, List, Optional

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from pydantic import BaseModel, Field


# --- Output Models ---


class EvaluationStrength(BaseModel):
    """Model for a single strength point."""
    text: str = Field(description="A strength point from the evaluation")
    confidence: float = Field(default=0.0, description="Confidence score 0-1")


class EvaluationImprovement(BaseModel):
    """Model for a single improvement suggestion."""
    text: str = Field(description="An improvement suggestion from the evaluation")
    confidence: float = Field(default=0.0, description="Confidence score 0-1")


class HREvaluation(BaseModel):
    """Structured HR evaluation result."""
    score: float = Field(description="Final score 0-100")
    feedback: str = Field(description="Human-readable feedback")
    strengths: List[EvaluationStrength] = Field(default_factory=list, description="Top strengths")
    improvements: List[EvaluationImprovement] = Field(default_factory=list, description="Top improvements")
    summary: str = Field(description="One-sentence summary")
    tone: str = Field(description="Tone classification: Excellent/Good/Solid")


# --- Prompt Templates ---


HR_EVALUATION_SYSTEM_PROMPT = """You are an expert HR interview coach evaluating a candidate's answer to a behavioral interview question.

Evaluate the answer based on these criteria:
1. STAR Method structure (Situation, Task, Action, Result) - look for clear storytelling
2. Relevance to the question and category
3. Specificity: concrete metrics, percentages, timelines, team sizes, measurable outcomes
4. Language quality: confidence, action verbs, minimal filler words
5. Appropriate depth: 70-180 word ideal range
6. Overall effectiveness for a placement interview

Provide a score out of 100, strengths (max 4), improvements (max 4), a tone classification (Excellent/Good/Solid), and a concise summary.

Be constructive and encouraging while being specific about areas for improvement.

Answer the candidate's response:
{answer}

Question: {question}
Category: {category}"""


HR_EVALUATION_HUMAN_PROMPT = """Evaluate the above HR interview answer honestly and thoroughly."""


json_parser = JsonOutputParser()


# --- Utility Functions ---


def _tokenize(text: str) -> List[str]:
    """Simple tokenization for word count."""
    return re.findall(r"[a-zA-Z']+", text.lower())


def _sentences(text: str) -> List[str]:
    """Split text into sentences."""
    raw = re.split(r"[.!?]+", text.strip())
    return [s.strip() for s in raw if len(s.strip()) > 0]


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    """Clamp a value within bounds."""
    return max(low, min(high, value))


def evaluate_hr_answer_fallback(question: str, category: str, answer: str) -> Dict[str, Any]:
    """Rule-based fallback evaluation (original implementation).
    Used when Gemini API is unavailable or returns errors.
    """
    from app.ai_service import evaluate_hr_answer as original_evaluate
    return original_evaluate(question, category, answer)


def evaluate_hr_answer_gemini(question: str, category: str, answer: str) -> Dict[str, Any]:
    """Evaluate an HR interview answer using Google Gemini via LangChain."""
    try:
        # Tokenize for word count analysis
        words = _tokenize(answer)
        word_count = len(words)
        sentences_list = _sentences(answer)
        sentence_count = max(len(sentences_list), 1)
        avg_sentence_len = word_count / sentence_count if sentence_count > 0 else 0
        unique_words = set(words)
        lexical_diversity = len(unique_words) / max(word_count, 1)

        # Check STAR components
        lower = answer.lower()
        star_markers = {
            "situation": ["when", "during", "while", "at my", "in my", "project", "semester", "internship", "team", "faced", "encountered"],
            "task": ["task", "goal", "responsibility", "needed to", "had to", "objective", "assigned", "challenge", "problem"],
            "action": ["implemented", "built", "created", "analyzed", "discussed", "organized", "led", "refactored", "tested", "designed", "solved", "decided", "approached", "coordinated", "developed"],
            "result": ["result", "outcome", "achieved", "improved", "reduced", "increased", "saved", "completed", "successfully", "learned", "feedback", "percent", "%", "award", "ahead of schedule"],
        }

        star_found = {}
        for phase, markers in star_markers.items():
            star_found[phase] = any(m in lower for m in markers)
        star_score = sum(1 for v in star_found.values() if v)

        # Metrics check
        has_metrics = bool(re.search(r"\b\d+[%+]?\b|\b(percent|hours|days|weeks|months|team of)\b", lower))

        # Filler words
        FILLER_WORDS = {"um", "uh", "like", "basically", "actually", "literally", "sorta", "kinda", "you know", "i mean", "stuff", "things", "maybe", "guess"}
        filler_hits = sum(1 for w in words if w in FILLER_WORDS)

        # Confident markers
        CONFIDENT_MARKERS = {"believe", "strongly", "clearly", "evidence", "data", "demonstrates", "recommend", "achieved", "delivered", "implemented", "resolved", "led", "designed", "improved", "increased", "reduced", "built", "spearheaded", "confident", "certainly", "specifically", "measurable", "impact"}
        confident_hits = sum(1 for cm in CONFIDENT_MARKERS if cm in lower)

        # Length scoring
        if word_count < 25:
            length_score = 10
        elif word_count < 55:
            length_score = 18
        elif word_count <= 260:
            length_score = 26
        else:
            length_score = 22

        # Keyword relevance
        q_kw = set(w for w in _tokenize(question) if len(w) > 3)
        a_kw = {w for w in words if len(w) > 3}
        overlap = q_kw & a_kw
        relevance_bonus = min(len(overlap) * 6, 18)

        # --- Call Gemini LLM for holistic evaluation ---

        # Build the prompt
        system_prompt = SystemMessagePromptTemplate.from_template(HR_EVALUATION_SYSTEM_PROMPT)
        human_prompt = HumanMessagePromptTemplate.from_template(HR_EVALUATION_HUMAN_PROMPT)

        prompt = ChatPromptTemplate.from_messages([system_prompt, human_prompt])

        # Create the evaluation chain
        evaluation_chain = prompt | llm | json_parser

        # Invoke with structured output
        context = {
            "question": question,
            "category": category,
            "answer": answer,
            "word_count": word_count,
            "sentence_count": sentence_count,
            "avg_sentence_len": round(avg_sentence_len, 1),
            "lexical_diversity": round(lexical_diversity, 2),
            "star_score": star_score,
            "has_metrics": has_metrics,
            "filler_hits": filler_hits,
            "confident_hits": confident_hits,
            "relevance_bonus": relevance_bonus,
        }

        raw_result = evaluation_chain.invoke(context)

        # Ensure we have proper types
        score = float(raw_result.get("score", 50.0))
        feedback = raw_result.get("feedback", "Good attempt at answering the question.")
        tone = raw_result.get("tone", "Solid starting draft")

        # Parse strengths
        strengths_list = raw_result.get("strengths", [])
        if isinstance(strengths_list, str):
            strengths_list = [s.strip() for s in strengths_list.split("\n") if s.strip()]
        strengths = [EvaluationStrength(text=s) for s in strengths_list[:4]]

        # Parse improvements
        improvements_list = raw_result.get("improvements", [])
        if isinstance(improvements_list, str):
            improvements_list = [i.strip() for i in improvements_list.split("\n") if i.strip()]
        improvements = [EvaluationImprovement(text=i) for i in improvements_list[:4]]

        # Generate summary
        summary = (
            f"Word count: {word_count} across {sentence_count} sentence(s). "
            f"STAR coverage: {star_score}/4. "
            f"{tone.lower()}"
        )

        # Fallback if score is unreasonable
        score = _clamp(score, 15.0, 98.0)
        if score < 20.0:
            # Use rule-based fallback
            from app.ai_service import evaluate_hr_answer as original_evaluate
            return original_evaluate(question, category, answer)

        return {
            "score": round(score, 1),
            "feedback": feedback,
            "strengths": [s.text for s in strengths],
            "improvements": [i.text for i in improvements],
            "summary": summary,
            "tone": tone,
            "model_used": "gemini-via-langchain",
        }

    except Exception as e:
        # Fallback to rule-based evaluation on error
        print(f"Gemini evaluation error: {e}")
        from app.ai_service import evaluate_hr_answer as original_evaluate
        return original_evaluate(question, category, answer)


# --- Batch Evaluation ---


def evaluate_batch_hr_answers(
    submissions: List[Dict[str, str]],
) -> List[Dict[str, Any]]:
    """Evaluate multiple HR answers in batch.

    Args:
        submissions: List of dicts with keys: question, category, answer

    Returns:
        List of evaluation results
    """
    results = []
    for submission in submissions:
        result = evaluate_hr_answer_gemini(
            question=submission["question"],
            category=submission["category"],
            answer=submission["answer"],
        )
        results.append(result)
    return results


# --- Integration with existing routes ---


def get_llm() -> ChatGoogleGenerativeAI:
    """Get the configured Gemini LLM instance."""
    return llm