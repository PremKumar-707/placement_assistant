# AI-Based Placement Training App - AI Evaluation & Code Runner Service

import json
import math
import re
import subprocess
import sys
import textwrap
import time
from typing import Any, Dict, List


FILLER_WORDS = {
    "um", "uh", "like", "basically", "actually", "literally", "sorta",
    "kinda", "you know", "i mean", "stuff", "things", "maybe", "guess",
}

TRANSITION_WORDS = {
    "however", "therefore", "moreover", "furthermore", "consequently",
    "additionally", "meanwhile", "similarly", "nevertheless", "firstly",
    "secondly", "finally", "overall", "consequently", "although", "whereas",
    "for example", "for instance", "in conclusion", "as a result", "in contrast",
}

CONFIDENT_MARKERS = {
    "believe", "strongly", "clearly", "evidence", "data", "demonstrates",
    "recommend", "achieved", "delivered", "implemented", "resolved", "led",
    "designed", "improved", "increased", "reduced", "built", "spearheaded",
    "confident", "certainly", "specifically", "measurable", "impact",
}

HEDGING_PHRASES = {
    "i think maybe", "i'm not sure", "sort of", "kind of", "probably",
    "i guess", "hopefully", "might be", "possibly",
}

STAR_MARKERS = {
    "situation": ["when", "during", "while", "at my", "in my", "project", "semester", "internship", "team", "faced", "encountered"],
    "task": ["task", "goal", "responsibility", "needed to", "had to", "objective", "assigned", "challenge", "problem"],
    "action": ["implemented", "built", "created", "analyzed", "discussed", "organized", "led", "refactored", "tested", "designed", "solved", "decided", "approached", "coordinated", "developed"],
    "result": ["result", "outcome", "achieved", "improved", "reduced", "increased", "saved", "completed", "successfully", "learned", "feedback", "percent", "%", "award", "ahead of schedule"],
}

STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of",
    "with", "by", "from", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could", "should",
    "can", "may", "might", "it", "its", "this", "that", "these", "those", "we",
    "they", "you", "your", "our", "their", "as", "into", "about", "what", "how",
}


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[a-zA-Z']+", text.lower())


def _sentences(text: str) -> List[str]:
    raw = re.split(r"[.!?]+", text.strip())
    return [s.strip() for s in raw if len(s.strip()) > 0]


def _clamp(value: float, low: float = 0.0, high: float = 10.0) -> float:
    return round(max(low, min(high, value)), 1)


def _content_keywords(*texts: str) -> set[str]:
    words: set[str] = set()
    for t in texts:
        for w in _tokenize(t):
            if len(w) > 3 and w not in STOPWORDS:
                words.add(w)
    return words


def evaluate_gd_response(topic_title: str, description: str, key_points: List[str], transcript: str) -> Dict[str, Any]:
    text = transcript.strip()
    lower = text.lower()
    words = _tokenize(text)
    word_count = len(words)
    sentences = _sentences(text)
    sentence_count = max(len(sentences), 1)
    avg_sentence_len = word_count / sentence_count
    unique_words = set(words)
    lexical_diversity = len(unique_words) / max(word_count, 1)

    filler_hits = sum(lower.count(fw) for fw in FILLER_WORDS if " " in fw)
    filler_hits += sum(1 for w in words if w in FILLER_WORDS)
    filler_ratio = filler_hits / max(word_count, 1)

    transition_hits = sum(1 for tw in TRANSITION_WORDS if tw in lower)
    confident_hits = sum(1 for cm in CONFIDENT_MARKERS if cm in lower)
    hedging_hits = sum(lower.count(hp) for hp in HEDGING_PHRASES)

    # Relevance vs topic & key points
    topic_kw = _content_keywords(topic_title, description, " ".join(key_points))
    student_kw = {w for w in unique_words if len(w) > 3 and w not in STOPWORDS}
    overlap = topic_kw & student_kw
    relevance_ratio = len(overlap) / max(min(len(topic_kw), 10), 1)

    # Sentence capitalization / punctuation heuristic for grammar
    properly_capitalized = sum(1 for s in sentences if s and s[0].isupper())
    cap_ratio = properly_capitalized / sentence_count
    has_punctuation = 1.0 if re.search(r"[.!?]", text) else 0.0
    double_spaces = len(re.findall(r"  +", text))
    grammar_penalty = (1.0 - cap_ratio) * 1.4 + (1.0 - has_punctuation) * 1.2 + min(double_spaces * 0.2, 0.8)
    grammar_penalty += min(filler_ratio * 12, 1.8)

    # Scores (0 - 10)
    length_factor = min(word_count / 110.0, 1.0)
    communication = _clamp(4.2 + length_factor * 2.8 + min(transition_hits * 0.65, 2.2) + (0.8 if 10 <= avg_sentence_len <= 24 else 0.0) - filler_ratio * 8)
    fluency = _clamp(4.8 + length_factor * 2.5 + min(transition_hits * 0.55, 1.8) - filler_ratio * 14 + (0.9 if 8 <= avg_sentence_len <= 26 else -0.4))
    grammar = _clamp(8.4 - grammar_penalty + (0.6 if word_count >= 40 else -0.6))
    vocabulary = _clamp(4.0 + lexical_diversity * 5.2 + min(sum(1 for w in unique_words if len(w) >= 8) * 0.3, 2.0))
    confidence = _clamp(5.0 + min(confident_hits * 0.6, 3.0) + length_factor * 1.5 - hedging_hits * 0.9 - filler_ratio * 6)
    content_relevance = _clamp(3.8 + relevance_ratio * 5.5 + (0.7 if any(ch.isdigit() for ch in text) else 0.0))
    participation = _clamp(3.0 + min(word_count / 130.0, 1.0) * 5.0 + min(sentence_count * 0.35, 2.0))

    total_score = round(
        (
            communication * 0.18
            + fluency * 0.14
            + grammar * 0.14
            + vocabulary * 0.12
            + confidence * 0.14
            + content_relevance * 0.18
            + participation * 0.10
        ) * 10,
        1,
    )

    strengths: List[str] = []
    improvements: List[str] = []

    if content_relevance >= 7.0:
        strengths.append("Strong alignment with the GD topic and key talking points.")
    else:
        improvements.append("Reference more topic-specific concepts and tie arguments back to the core prompt.")

    if transition_hits >= 2:
        strengths.append("Effective use of discourse markers to structure arguments clearly.")
    else:
        improvements.append("Use connectors like 'however', 'moreover', and 'for example' to improve flow.")

    if word_count >= 80:
        strengths.append("Well-developed response length demonstrating active participation.")
    else:
        improvements.append("Expand your contribution to ~90-150 words with a clear opening, evidence, and conclusion.")

    if filler_hits == 0:
        strengths.append("Clean delivery with no filler words detected.")
    else:
        improvements.append(f"Reduce filler words ({filler_hits} detected) for crisper executive presence.")

    if any(ch.isdigit() for ch in text):
        strengths.append("Supported points with concrete numbers or examples.")
    else:
        improvements.append("Strengthen arguments with data points, real-world examples, or statistics.")

    if hedging_hits > 0:
        improvements.append("Replace tentative phrasing ('maybe', 'I guess') with assertive, evidence-backed statements.")

    if not strengths:
        strengths.append("Clear attempt to address the discussion topic constructively.")

    summary = (
        f"You contributed {word_count} words across {sentence_count} sentence(s), achieving an overall score of "
        f"{total_score}/100. "
        + ("Strong balanced performance!" if total_score >= 78 else
           "Solid foundation with clear areas to elevate your delivery." if total_score >= 58 else
           "Keep practicing structured openings, concrete examples, and smoother transitions.")
    )

    return {
        "communication": communication,
        "fluency": fluency,
        "grammar": grammar,
        "vocabulary": vocabulary,
        "confidence": confidence,
        "content_relevance": content_relevance,
        "participation": participation,
        "total_score": total_score,
        "strengths": strengths[:4],
        "improvements": improvements[:4],
        "summary": summary,
    }


def evaluate_hr_answer(question: str, category: str, answer: str) -> Dict[str, Any]:
    text = answer.strip()
    lower = text.lower()
    words = _tokenize(text)
    word_count = len(words)
    sentences = _sentences(text)

    # Check STAR components
    star_found = {}
    for phase, markers in STAR_MARKERS.items():
        star_found[phase] = any(m in lower for m in markers)
    star_score = sum(1 for v in star_found.values() if v)

    # Relevance to question
    q_kw = _content_keywords(question, category)
    a_kw = {w for w in words if len(w) > 3 and w not in STOPWORDS}
    overlap = q_kw & a_kw
    relevance_bonus = min(len(overlap) * 6, 18)

    # Specificity: numbers, percentages, concrete outcomes
    has_metrics = bool(re.search(r"\b\d+[%+]?|\b(percent|hours|days|weeks|months|team of)\b", lower))
    filler_hits = sum(1 for w in words if w in FILLER_WORDS)
    confident_hits = sum(1 for cm in CONFIDENT_MARKERS if cm in lower)

    # Length calibration (ideal ~60-220 words)
    if word_count < 25:
        length_score = 10
    elif word_count < 55:
        length_score = 18
    elif word_count <= 260:
        length_score = 26
    else:
        length_score = 22

    score = (
        20
        + length_score
        + star_score * 8.5
        + relevance_bonus
        + (7 if has_metrics else 0)
        + min(confident_hits * 2.5, 8)
        - min(filler_hits * 2.5, 10)
    )
    score = round(max(15.0, min(98.0, score)), 1)

    strengths: List[str] = []
    improvements: List[str] = []

    if star_score >= 3:
        strengths.append(f"Good narrative structure covering {star_score}/4 STAR elements.")
    else:
        missing = [k.capitalize() for k, v in star_found.items() if not v]
        improvements.append(f"Strengthen structure using the STAR method — add clearer {', '.join(missing)} details.")

    if has_metrics:
        strengths.append("Included concrete metrics or measurable timeframes to back up your answer.")
    else:
        improvements.append("Add quantifiable results (e.g., % improved, time saved, team size) to make your answer memorable.")

    if word_count >= 60:
        strengths.append("Appropriate depth and detail for an interview response.")
    else:
        improvements.append("Elaborate more (aim for 70-180 words) so the interviewer sees your thought process.")

    if confident_hits >= 2:
        strengths.append("Used strong action verbs that highlight personal ownership.")
    else:
        improvements.append("Use stronger action verbs like 'designed', 'resolved', 'led', or 'delivered' to emphasize ownership.")

    if filler_hits > 1:
        improvements.append("Trim filler words to sound more composed and concise.")

    if not strengths:
        strengths.append("Clear attempt to stay focused on the interviewer's prompt.")

    if score >= 82:
        tone = "Excellent, interview-ready response!"
    elif score >= 65:
        tone = "Good response with strong potential."
    else:
        tone = "Solid starting draft — adding structure and measurable outcomes will raise this significantly."

    feedback = (
        f"{tone} Word count: {word_count} across {max(len(sentences), 1)} sentence(s). "
        f"STAR coverage: {star_score}/4 ({', '.join(k.upper()[0] for k, v in star_found.items() if v) or 'none detected'}). "
        f"Relevance overlap: {len(overlap)} key concept(s)."
    )

    return {
        "score": score,
        "feedback": feedback,
        "strengths": strengths[:4],
        "improvements": improvements[:4],
    }


def _build_runner_script() -> str:
    return textwrap.dedent("""
        import json
        import sys
        import time
        import traceback
        import tracemalloc

        payload = json.loads(sys.stdin.read())
        code = payload["code"]
        func_name = payload["function_name"]
        test_cases = payload["test_cases"]

        # Capture user output separately
        import io, contextlib

        tracemalloc.start()
        start = time.perf_counter()
        namespace = {}
        results = []
        fatal_error = None

        try:
            with contextlib.redirect_stdout(io.StringIO()):
                exec(compile(code, "<submission>", "exec"), namespace)
            fn = namespace.get(func_name)
            if not callable(fn):
                fatal_error = f"Function '{func_name}' not found. Please keep the required function signature."
            else:
                for tc in test_cases:
                    args = tc["input"]
                    expected = tc["expected"]
                    label = tc.get("label", str(args))
                    try:
                        if isinstance(args, list):
                            actual = fn(*args)
                        else:
                            actual = fn(args)
                        passed = (actual == expected)
                        results.append({
                            "label": label,
                            "input": args,
                            "expected": expected,
                            "actual": actual,
                            "passed": bool(passed),
                            "error": None,
                        })
                    except Exception as e:
                        results.append({
                            "label": label,
                            "input": args,
                            "expected": expected,
                            "actual": None,
                            "passed": False,
                            "error": f"{type(e).__name__}: {e}",
                        })
        except Exception as e:
            tb_lines = traceback.format_exception_only(type(e), e)
            fatal_error = "".join(tb_lines).strip()

        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        _, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        print(json.dumps({
            "results": results,
            "fatal_error": fatal_error,
            "execution_time": elapsed_ms,
            "memory_usage": int(peak_bytes / 1024),
        }, default=str))
    """)


def run_python_code(code: str, function_name: str, test_cases: List[Dict[str, Any]], timeout_sec: float = 3.0) -> Dict[str, Any]:
    runner_script = _build_runner_script()
    payload = json.dumps({
        "code": code,
        "function_name": function_name,
        "test_cases": test_cases,
    })

    t0 = time.perf_counter()
    try:
        proc = subprocess.run(
            [sys.executable, "-I", "-c", runner_script],
            input=payload,
            text=True,
            capture_output=True,
            timeout=timeout_sec,
        )
    except subprocess.TimeoutExpired:
        return {
            "passed": False,
            "passed_count": 0,
            "total_count": len(test_cases),
            "test_results": [],
            "error_message": f"Time Limit Exceeded ({timeout_sec}s). Check for infinite loops.",
            "execution_time": round(timeout_sec * 1000, 2),
            "memory_usage": 0,
        }
    except Exception as exc:
        return {
            "passed": False,
            "passed_count": 0,
            "total_count": len(test_cases),
            "test_results": [],
            "error_message": f"Execution error: {exc}",
            "execution_time": round((time.perf_counter() - t0) * 1000, 2),
            "memory_usage": 0,
        }

    if proc.returncode != 0:
        err = (proc.stderr or "Runtime error").strip()
        return {
            "passed": False,
            "passed_count": 0,
            "total_count": len(test_cases),
            "test_results": [],
            "error_message": err[:1000],
            "execution_time": round((time.perf_counter() - t0) * 1000, 2),
            "memory_usage": 0,
        }

    try:
        out = json.loads(proc.stdout.strip())
    except json.JSONDecodeError:
        return {
            "passed": False,
            "passed_count": 0,
            "total_count": len(test_cases),
            "test_results": [],
            "error_message": (proc.stdout or proc.stderr or "Invalid runner output")[:1000],
            "execution_time": round((time.perf_counter() - t0) * 1000, 2),
            "memory_usage": 0,
        }

    results = out.get("results", [])
    fatal_error = out.get("fatal_error")
    passed_count = sum(1 for r in results if r.get("passed"))
    total_count = len(test_cases)

    return {
        "passed": (not fatal_error) and passed_count == total_count and total_count > 0,
        "passed_count": passed_count,
        "total_count": total_count,
        "test_results": results,
        "error_message": fatal_error,
        "execution_time": out.get("execution_time", 0.0),
        "memory_usage": out.get("memory_usage", 0),
    }


def generate_recommendations(module_scores: Dict[str, float]) -> List[str]:
    recs: List[str] = []
    ordered = sorted(module_scores.items(), key=lambda kv: kv[1])
    for key, score in ordered:
        if key == "aptitude":
            if score == 0:
                recs.append("Start with a quick Quantitative or Logical Aptitude quiz to establish your baseline.")
            elif score < 70:
                recs.append("Review Aptitude explanations for missed questions and aim for 75%+ accuracy under time pressure.")
        elif key == "gd":
            if score == 0:
                recs.append("Complete your first Group Discussion practice to get a 7-dimension communication breakdown.")
            elif score < 70:
                recs.append("Boost your GD score by opening with a crisp thesis and adding transitions and concrete data.")
        elif key == "programming":
            if score == 0:
                recs.append("Solve your first Easy Python coding challenge (e.g., Two Sum or FizzBuzz) to warm up.")
            elif score < 70:
                recs.append("Practice more medium coding problems and double-check edge cases like empty inputs.")
        elif key == "hr":
            if score == 0:
                recs.append("Answer 1-2 HR behavioral questions using the STAR method (Situation, Task, Action, Result).")
            elif score < 70:
                recs.append("Quantify outcomes in your HR answers (percentages, timelines, impact) to score 80+.")
    if not recs:
        recs.append("Great momentum across every module! Try Hard difficulty questions to sharpen your interview edge.")
    return recs[:3]


import re
from typing import Dict, Any, List


def parse_resume_text(content: str) -> Dict[str, Any]:
    """Parse resume text to extract structured information."""

    text = content.strip()
    lower_text = text.lower()

    # -----------------------------
    # 1. Extract Skills
    # -----------------------------

    skill_keywords = [
        "python", "java", "javascript", "c++", "c#", "ruby", "go", "rust",
        "docker", "kubernetes", "aws", "gcp", "azure", "sql", "mysql",
        "postgresql", "mongodb", "redis", "elasticsearch", "git",
        "tensorflow", "pytorch", "scikit-learn", "node.js", "react",
        "angular", "vue", "django", "flask", "express", "fastapi",
        "html", "css", "typescript", "webpack", "jenkins", "ci/cd",
        "agile", "scrum", "tdd", "bdd", "rest", "api", "microservices",
        "machine learning", "data analysis", "data science", "excel",
        "bash", "linux", "windows", "macos"
    ]

    found_skills: List[str] = []

    for skill in skill_keywords:
        pattern = rf"(?<!\w){re.escape(skill)}(?!\w)"

        if re.search(pattern, lower_text):
            found_skills.append(skill)

    # Remove duplicates while preserving order
    found_skills = list(dict.fromkeys(found_skills))

    # -----------------------------
    # 2. Extract Experience
    # -----------------------------

    experience_matches = re.findall(
        r"\b(\d+(?:\.\d+)?)\s*(years?|months?)\b",
        lower_text
    )

    experience: List[str] = [
        f"{number} {unit}"
        for number, unit in experience_matches
    ]

    # -----------------------------
    # 3. Extract Projects
    # -----------------------------

    project_keywords = [
        "project",
        "developed",
        "built",
        "created",
        "implemented"
    ]

    projects: List[str] = []

    for line in text.splitlines():

        line = line.strip()
        line_lower = line.lower()

        if any(
            re.search(rf"\b{re.escape(kw)}\b", line_lower)
            for kw in project_keywords
        ):
            if len(line) > 10:

                # Remove bullet points and numbered prefixes
                cleaned_line = re.sub(
                    r"^(?:[-*•]\s*|\d+[.)]\s*)",
                    "",
                    line
                ).strip()

                if cleaned_line:
                    projects.append(cleaned_line)

    # Fallback if no projects are detected
    if not projects:
        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        projects = lines[-3:] if lines else []

    # Remove duplicate projects
    projects = list(dict.fromkeys(projects))

    # -----------------------------
    # 4. Return Structured Data
    # -----------------------------

    return {
        "parsed_text": text,
        "skills_extracted": found_skills,
        "experience_extracted": experience,
        "projects_extracted": projects[:5]
    }