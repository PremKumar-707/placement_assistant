# AI-Based Placement Training App
# AI-Powered Real-Time Visual Group Discussion Engine
# - 5 Photorealistic AI Personas (Moderator + 4 Panelists)
# - Context-Aware Conversational Engine (Conversation Memory, Turn-Taking, Anti-Repetition)
# - Optional Gemini/OpenAI REST API Upgrade (stdlib urllib, zero extra packages)
# - Transparent 100-Mark AI Evaluation Engine (No Facial Scoring, No Fabricated Scores)

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional, Tuple


# ============================================================
# 5 REALISTIC AI VIRTUAL GD PARTICIPANTS
# ============================================================

AI_PERSONAS: List[Dict[str, Any]] = [
    {
        "id": "meera",
        "name": "Dr. Meera Nair",
        "role": "moderator",
        "title": "AI Moderator",
        "personality": "Calm, structured, inclusive, keeps discussion balanced and goal-focused.",
        "stance_style": "Neutral facilitator — frames key questions, summarizes themes, invites everyone.",
        "avatar_url": "/avatars/meera.jpg",
        "accent_color": "#6366f1",
        "voice_gender": "female",
        "voice_pitch": 1.0,
        "voice_rate": 0.96,
        "voice_lang_hints": ["en-IN", "en-GB", "en-US"],
    },
    {
        "id": "aarav",
        "name": "Aarav Mehta",
        "role": "ai",
        "title": "Analytical Strategist",
        "personality": "Data-driven, methodical, evaluates measurable ROI, scale, and evidence.",
        "stance_style": "Focuses on metrics, long-term feasibility, and root-cause trade-offs.",
        "avatar_url": "/avatars/aarav.jpg",
        "accent_color": "#0ea5e9",
        "voice_gender": "male",
        "voice_pitch": 0.92,
        "voice_rate": 1.02,
        "voice_lang_hints": ["en-IN", "en-US", "en-GB"],
    },
    {
        "id": "priya",
        "name": "Priya Sharma",
        "role": "ai",
        "title": "Empathetic Collaborator",
        "personality": "Warm, human-centered, champions inclusion, ethics, and stakeholder impact.",
        "stance_style": "Connects ideas across speakers, elevates human well-being and fairness.",
        "avatar_url": "/avatars/priya.jpg",
        "accent_color": "#10b981",
        "voice_gender": "female",
        "voice_pitch": 1.12,
        "voice_rate": 0.99,
        "voice_lang_hints": ["en-IN", "en-US", "en-GB"],
    },
    {
        "id": "rohan",
        "name": "Rohan Kapoor",
        "role": "ai",
        "title": "Devil's Advocate",
        "personality": "Sharp, respectful challenger who stress-tests assumptions and risks.",
        "stance_style": "Politely disagrees, highlights edge cases, asks probing counter-questions.",
        "avatar_url": "/avatars/rohan.jpg",
        "accent_color": "#f59e0b",
        "voice_gender": "male",
        "voice_pitch": 0.84,
        "voice_rate": 1.05,
        "voice_lang_hints": ["en-GB", "en-IN", "en-US"],
    },
    {
        "id": "ananya",
        "name": "Ananya Iyer",
        "role": "ai",
        "title": "Innovation Pragmatist",
        "personality": "Energetic, execution-focused, bridges theory with real-world solutions.",
        "stance_style": "Proposes actionable frameworks, hybrid pilots, and practical next steps.",
        "avatar_url": "/avatars/ananya.jpg",
        "accent_color": "#a855f7",
        "voice_gender": "female",
        "voice_pitch": 1.05,
        "voice_rate": 1.07,
        "voice_lang_hints": ["en-IN", "en-AU", "en-US"],
    },
]

PERSONA_BY_ID: Dict[str, Dict[str, Any]] = {p["id"]: p for p in AI_PERSONAS}


# ============================================================
# NLP HELPERS (Transparent Signal Extraction)
# ============================================================

STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of",
    "with", "by", "from", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could", "should",
    "can", "may", "might", "it", "its", "this", "that", "these", "those", "we",
    "they", "you", "your", "our", "their", "as", "into", "about", "what", "how",
    "who", "when", "where", "which", "very", "also", "just", "really", "then",
    "than", "more", "most", "some", "many", "much", "such", "only", "even",
}

FILLER_PHRASES = ["you know", "i mean", "kind of", "sort of", "basically speaking"]
FILLER_WORDS = {"um", "uh", "erm", "like", "basically", "actually", "literally", "sorta", "kinda", "maybe", "stuff"}

LOGICAL_MARKERS = [
    "because", "therefore", "however", "consequently", "moreover", "furthermore",
    "although", "whereas", "while", "if", "unless", "implies", "leads to",
    "trade-off", "tradeoff", "on the other hand", "for example", "for instance",
    "in contrast", "as a result", "evidence", "data", "firstly", "secondly",
    "balance", "depends on", "risk", "benefit", "root cause", "long-term",
]

DISCOURSE_MARKERS = [
    "additionally", "specifically", "overall", "in summary", "to conclude",
    "key point", "first", "second", "third", "finally", "another perspective",
    "clearly", "importantly", "notably", "fundamentally",
]

LISTENING_MARKERS = [
    "agree with", "building on", "adding to", "as mentioned", "you raised",
    "good point", "fair point", "valid point", "i hear", "respectfully disagree",
    "i see your point", "unlike what", "in response", "that question",
    "aarav", "priya", "rohan", "ananya", "meera", "earlier", "previously",
    "take a step back", "what you said", "counter that", "complement",
]


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[a-zA-Z0-9']+", text.lower())


def _content_words(text: str) -> set[str]:
    return {w for w in _tokenize(text) if len(w) > 3 and w not in STOPWORDS}


def _sentences(text: str) -> List[str]:
    return [s.strip() for s in re.split(r"[.!?]+", text.strip()) if s.strip()]


def _clamp(val: float, low: float, high: float) -> float:
    return round(max(low, min(high, val)), 1)


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def compute_topic_relevance(
    topic_title: str,
    topic_description: str,
    key_points: List[str],
    utterance: str,
) -> float:
    """Compute transparent 0-100 topic relevance score for a single utterance."""
    u_words = _content_words(utterance)
    if not u_words:
        return 0.0
    topic_words = _content_words(f"{topic_title} {topic_description} {' '.join(key_points)}")
    if not topic_words:
        return 60.0

    # Exact stem-prefix overlap (first 4 chars) helps catch plural/verb forms
    t_stems = {w[:5] for w in topic_words}
    u_stems = {w[:5] for w in u_words}
    overlap_stems = t_stems & u_stems

    # Also award partial credit for domain-analytical terms used constructively
    analytical_bonus = len(u_words & {"impact", "ethics", "skills", "cost", "growth", "future", "policy", "people", "system", "quality", "solution", "risk", "balance", "efficiency", "team", "society", "value", "learning"})
    raw_ratio = (len(overlap_stems) / max(min(len(t_stems), 7), 1)) * 78.0
    score = raw_ratio + min(analytical_bonus * 5.0, 22.0) + (8.0 if len(u_words) >= 8 else 0.0)
    return _clamp(score, 10.0, 99.0)


def _extract_focus_phrase(text: str) -> str:
    """Pick a meaningful short phrase from the user's message to reference naturally."""
    cleaned = re.sub(r"\s+", " ", text.strip())
    words = [w for w in _tokenize(cleaned) if len(w) > 3 and w not in STOPWORDS]
    if not words:
        return "that perspective"
    # Prefer informative longer keywords (up to 2)
    unique_ordered: List[str] = []
    for w in words:
        if w not in unique_ordered:
            unique_ordered.append(w)
    if len(unique_ordered) >= 2:
        return f"{unique_ordered[0]} and {unique_ordered[1]}"
    return unique_ordered[0]


# ============================================================
# OPTIONAL LLM CALL (STDLIB URLLIB — ZERO EXTRA DEPENDENCIES)
# ============================================================

def _call_optional_llm(system_prompt: str, user_prompt: str) -> Optional[str]:
    """Call Gemini or OpenAI REST API if an API key is configured in environment."""
    gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if gemini_key:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={gemini_key}"
            body = json.dumps({
                "system_instruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                "generationConfig": {"temperature": 0.78, "maxOutputTokens": 180},
            }).encode("utf-8")
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                candidates = data.get("candidates", [])
                if candidates:
                    text = candidates[0]["content"]["parts"][0]["text"].strip()
                    if text:
                        return text
        except (urllib.error.URLError, KeyError, IndexError, TimeoutError, Exception):
            pass

    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key:
        try:
            body = json.dumps({
                "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.78,
                "max_tokens": 170,
            }).encode("utf-8")
            req = urllib.request.Request(
                "https://api.openai.com/v1/chat/completions",
                data=body,
                headers={"Content-Type": "application/json", "Authorization": f"Bearer {openai_key}"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                text = data["choices"][0]["message"]["content"].strip()
                if text:
                    return text
        except (urllib.error.URLError, KeyError, IndexError, TimeoutError, Exception):
            pass

    return None


# ============================================================
# CONTEXT-AWARE AI VIRTUAL GD TURN ENGINE
# ============================================================

def generate_moderator_intro(
    topic_title: str,
    topic_description: str,
    key_points: List[str],
    student_name: str,
) -> Dict[str, Any]:
    kp_text = ", ".join(key_points[:3]) if key_points else "opportunities, risks, and real-world trade-offs"
    first_name = (student_name or "there").split()[0]

    sys_p = (
        "You are Dr. Meera Nair, a poised, warm corporate GD moderator opening a campus placement "
        "group discussion with 4 AI panelists (Aarav, Priya, Rohan, Ananya) and a student named "
        f"{first_name}. Speak naturally in 2-3 concise spoken sentences (max 65 words). No markdown."
    )
    usr_p = f"Topic: {topic_title}. Context: {topic_description}. Key angles: {kp_text}. Welcome everyone and open the floor."
    llm_text = _call_optional_llm(sys_p, usr_p)

    content = llm_text or (
        f"Welcome everyone, and glad to have you with us, {first_name}. Today our group discussion topic is "
        f"'{topic_title}'. We will explore perspectives around {kp_text}. "
        f"Let us keep this respectful, structured, and evidence-backed—Aarav, would you like to kick us off?"
    )
    return {
        "persona": PERSONA_BY_ID["meera"],
        "content": content,
        "intent_tag": "intro",
        "next_phase": "exploration",
        "prompt_user": False,
    }


def _pick_next_persona(
    memory: Dict[str, Any],
    recent_turns: List[Dict[str, Any]],
    responding_to_user: bool,
) -> Tuple[Dict[str, Any], str]:
    """Turn-taking logic: avoid repeating the last speaker and balance airtime."""
    panelist_ids = ["aarav", "priya", "rohan", "ananya"]
    speak_counts: Dict[str, int] = memory.get("persona_counts", {pid: 0 for pid in panelist_ids + ["meera"]})
    last_speaker = recent_turns[-1]["speaker_id"] if recent_turns else ""
    turn_num = len(recent_turns)

    # Every ~5 turns (or after opening), moderator checks in & encourages user if quiet
    user_turns = memory.get("user_turns", 0)
    if not responding_to_user and turn_num in (4, 8, 12) and last_speaker != "meera":
        if user_turns == 0 or turn_num == 8:
            return PERSONA_BY_ID["meera"], "prompt"
        return PERSONA_BY_ID["meera"], "synthesis"

    # Sort panelists by lowest speak count, excluding immediate last speaker
    candidates = [pid for pid in panelist_ids if pid != last_speaker]
    candidates.sort(key=lambda pid: (speak_counts.get(pid, 0), panelist_ids.index(pid)))

    # If user just spoke, pick someone whose style makes a great natural follow-up
    if responding_to_user:
        chosen_id = candidates[0]
        intent_cycle = {
            "aarav": "followup",
            "priya": "agree",
            "rohan": "disagree",
            "ananya": "counter",
        }
        return PERSONA_BY_ID[chosen_id], intent_cycle.get(chosen_id, "followup")

    chosen_id = candidates[0]
    if turn_num <= 3:
        return PERSONA_BY_ID[chosen_id], "contribution"
    intents = {"aarav": "contribution", "priya": "agree", "rohan": "disagree", "ananya": "counter"}
    return PERSONA_BY_ID[chosen_id], intents.get(chosen_id, "contribution")


def _build_contextual_fallback(
    persona: Dict[str, Any],
    intent_tag: str,
    topic_title: str,
    key_points: List[str],
    recent_turns: List[Dict[str, Any]],
    user_last_text: Optional[str],
    student_name: str,
    used_templates: List[str],
) -> Tuple[str, bool]:
    """Generate varied, context-aware, non-repetitive spoken replies referencing conversation history."""
    first_name = (student_name or "you").split()[0]
    kp_idx = len(recent_turns) % max(len(key_points), 1)
    active_kp = key_points[kp_idx] if key_points else "long-term sustainability"
    alt_kp = key_points[(kp_idx + 1) % max(len(key_points), 1)] if key_points else "implementation quality"
    last_ai = next((t for t in reversed(recent_turns) if t["speaker_role"] in ("ai", "moderator") and t["speaker_id"] != persona["id"]), None)
    last_ai_name = last_ai["speaker_name"].split()[0] if last_ai else "Aarav"
    prompt_user = False

    if user_last_text:
        focus = _extract_focus_phrase(user_last_text)
        user_lower = user_last_text.lower()
        is_positive = any(w in user_lower for w in ["benefit", "good", "help", "improve", "support", "opportunity", "better", "important", "yes", "agree", "effective"])
        is_cautious = any(w in user_lower for w in ["risk", "problem", "harm", "lose", "concern", "challenge", "bad", "disagree", "however", "cost", "privacy", "limit"])

        options_by_persona: Dict[str, List[Tuple[str, bool]]] = {
            "aarav": [
                (f"That's a strong angle on {focus}, {first_name}. If we look at the measurable impact around {active_kp}, what single metric would convince skeptics that this approach actually works?", True),
                (f"I see what you mean about {focus}. To validate that objectively, we should benchmark outcomes before and after scaling—especially around {active_kp}. Do you think short-term results justify the upfront cost?", True),
            ],
            "priya": [
                (f"I really appreciate how you highlighted {focus}, {first_name}. When people feel heard on {active_kp}, adoption rises naturally. Building on that, how do we make sure smaller or less privileged groups aren't left behind?", True),
                (f"Agreed, {first_name}—your point on {focus} captures the human side that data alone sometimes misses. Pairing that empathy with clear guardrails on {alt_kp} feels like the healthiest path forward.", False),
            ],
            "rohan": [
                (f"I respectfully push back a bit on {focus}, {first_name}. While {'the upside sounds compelling' if is_positive else 'your caution is fair'}, real-world rollouts often stumble on {active_kp}. What happens if the opposite trend plays out?", True),
                (f"Interesting take on {focus}, though let me play devil's advocate for a second. {'Even if benefits show up early' if not is_cautious else 'If we move too cautiously'}, couldn't we lose momentum on {alt_kp}? Where would you draw the line?", True),
            ],
            "ananya": [
                (f"Building directly on your point about {focus}, {first_name}, I think a phased pilot solves both concerns. Teams could test {active_kp} for ninety days, gather honest feedback, and refine before going full scale.", False),
                (f"That connects nicely to {topic_title}. Your focus on {focus} is exactly what practical execution needs—especially if we combine it with accountability on {alt_kp}. Which stakeholder should own that first step?", True),
            ],
            "meera": [
                (f"Thank you for sharing that, {first_name}. Connecting {focus} with the earlier points on {active_kp} moves our discussion forward nicely. Panelists, how can we turn these ideas into one balanced recommendation?", False),
            ],
        }
        pool = options_by_persona.get(persona["id"], options_by_persona["priya"])
    elif intent_tag == "prompt":
        pool = [
            (f"We have heard rich points from the panel on {active_kp}. {first_name}, we would love your perspective—do you lean more toward the benefits or the risks so far?", True),
            (f"Let me pause for a moment and bring {first_name} into the room. Between {active_kp} and {alt_kp}, which factor do you think deserves top priority in '{topic_title}'?", True),
        ]
    elif intent_tag == "synthesis":
        pool = [
            (f"Great momentum, everyone. So far we've touched on both {active_kp} and {alt_kp}, weighing innovation against practical risk. Let's sharpen our thinking—what one concrete solution can we all agree on?", False),
            (f"Let's briefly synthesize before our final round: strong arguments have emerged around {active_kp}, alongside real caveats on {alt_kp}. {first_name}, feel free to add a closing takeaway anytime.", True),
        ]
    else:
        pool_map: Dict[str, List[Tuple[str, bool]]] = {
            "aarav": [
                (f"Looking at '{topic_title}' objectively, the numbers around {active_kp} matter most. Whenever organizations prioritize measurable baselines instead of hype, long-term outcomes improve sharply.", False),
                (f"To add an analytical lens to what {last_ai_name} said: efficiency gains mean little unless we track retention, cost per unit, and quality around {alt_kp}.", False),
            ],
            "priya": [
                (f"I agree with parts of what {last_ai_name} raised, yet we cannot overlook the human experience behind {active_kp}. Trust and fairness decide whether any policy truly endures.", False),
                (f"Zooming out to stakeholders, {alt_kp} affects everyday people differently. Giving teams transparent guidelines and support makes transitions far smoother than sudden mandates.", False),
            ],
            "rohan": [
                (f"Let me politely challenge the consensus here. Everyone praises {active_kp}, but what about unintended consequences when incentives drift? Without checks on {alt_kp}, downsides compound fast.", False),
                (f"I hear {last_ai_name}'s optimism, though execution rarely looks as clean on the ground. We need to ask who bears the cost if our assumptions about {active_kp} turn out wrong.", False),
            ],
            "ananya": [
                (f"Rather than treating this as an all-or-nothing debate, hybrid execution usually wins. Start small around {active_kp}, measure weekly friction, and iterate fast—that removes guesswork.", False),
                (f"Building on {last_ai_name}'s insight, modern teams solve {alt_kp} through clear ownership and continuous upskilling instead of rigid rules alone.", False),
            ],
            "meera": [
                (f"Thank you for keeping this grounded. Let's explore how {active_kp} interacts with {alt_kp} next.", False),
            ],
        }
        pool = pool_map.get(persona["id"], pool_map["aarav"])

    # Pick first unused template signature to guarantee zero repetition
    for text, p_user in pool:
        sig = f"{persona['id']}:{text[:38]}"
        if sig not in used_templates:
            used_templates.append(sig)
            return text, p_user

    # Ultimate fallback combining turn index cleanly
    fallback_text = (
        f"Considering turn {len(recent_turns) + 1} of our debate on '{topic_title}', "
        f"balancing {active_kp} with {alt_kp} remains essential. "
        + (f"{first_name}, what's your quick take on that trade-off?" if persona["id"] == "meera" else f"I'm curious how we can make that practical starting today.")
    )
    return fallback_text, (persona["id"] == "meera")


def generate_ai_turn(
    topic_title: str,
    topic_description: str,
    key_points: List[str],
    student_name: str,
    recent_turns: List[Dict[str, Any]],
    memory: Dict[str, Any],
    user_last_text: Optional[str] = None,
) -> Dict[str, Any]:
    """Generate the next contextual AI participant response with memory & turn-taking."""
    responding_to_user = bool(user_last_text and user_last_text.strip())
    persona, intent_tag = _pick_next_persona(memory, recent_turns, responding_to_user)

    history_snippet = "\n".join(
        f"- {t['speaker_name']} ({t['speaker_role']}): {t['content']}"
        for t in recent_turns[-8:]
    )

    sys_p = (
        f"You are {persona['name']} ({persona['title']}) in a live placement Group Discussion. "
        f"Personality: {persona['personality']} Style: {persona['stance_style']}. "
        f"Intent for this turn: {intent_tag}. "
        "Rules: Respond in 2-3 natural spoken sentences (max 65 words). Never repeat earlier arguments. "
        "Reference the previous speaker or student naturally. No bullet lists, no markdown, no prefixes like 'Aarav:'."
    )
    usr_p = (
        f"GD Topic: {topic_title}\nDescription: {topic_description}\n"
        f"Key Points: {', '.join(key_points)}\n"
        f"Student name: {student_name}\n"
        f"Recent conversation:\n{history_snippet}\n"
        + (f"Student just said: '{user_last_text}'\nReply directly and contextually to the student." if responding_to_user else "Take the next natural turn in the group discussion.")
    )

    llm_text = _call_optional_llm(sys_p, usr_p)
    used_templates = list(memory.get("used_templates", []))

    if llm_text:
        content = re.sub(rf"^{re.escape(persona['name'].split()[0])}\s*:\s*", "", llm_text).strip()
        prompt_user = "?" in content or (intent_tag == "prompt")
    else:
        content, prompt_user = _build_contextual_fallback(
            persona=persona,
            intent_tag=intent_tag,
            topic_title=topic_title,
            key_points=key_points,
            recent_turns=recent_turns,
            user_last_text=user_last_text,
            student_name=student_name,
            used_templates=used_templates,
        )

    # Update conversation memory cleanly
    counts = dict(memory.get("persona_counts", {}))
    counts[persona["id"]] = counts.get(persona["id"], 0) + 1
    memory["persona_counts"] = counts
    memory["used_templates"] = used_templates

    total_after = len(recent_turns) + 1
    if total_after <= 2:
        next_phase = "opening"
    elif total_after <= 6:
        next_phase = "exploration"
    elif total_after <= 11:
        next_phase = "debate"
    else:
        next_phase = "synthesis"

    return {
        "persona": persona,
        "content": content,
        "intent_tag": intent_tag,
        "next_phase": next_phase,
        "prompt_user": prompt_user,
        "memory": memory,
    }


# ============================================================
# 100-MARK TRANSPARENT AI EVALUATION ENGINE
# Rubric:
#   1. Communication Skills — 20 marks
#   2. Content Quality      — 20 marks
#   3. Fluency              — 20 marks
#   4. Logical Thinking     — 15 marks
#   5. Team Participation   — 15 marks
#   6. Listening Skills     — 10 marks
#   TOTAL = 100 marks
# ============================================================

def evaluate_visual_gd_participant(
    participant_name: str,
    topic_title: str,
    topic_description: str,
    key_points: List[str],
    participant_turns: List[Dict[str, Any]],
    all_turns: List[Dict[str, Any]],
    speaking_duration_seconds: float,
    total_participants: int,
) -> Dict[str, Any]:
    """
    Evaluate a participant strictly from their actual spoken transcript & duration.
    - NEVER evaluates personality, intelligence, or confidence from facial appearance.
    - NEVER invents scores when speech data is missing.
    """
    cleaned_turns = [t for t in participant_turns if (t.get("content") or "").strip()]
    full_text = " ".join(t["content"].strip() for t in cleaned_turns)
    words = _tokenize(full_text)
    word_count = len(words)

    # STRICT GUARD: Do not invent scores when speech data is missing!
    if not cleaned_turns or word_count < 3:
        return {
            "has_speech_data": False,
            "overall_score": None,
            "communication": None,
            "content_quality": None,
            "fluency": None,
            "logical_thinking": None,
            "team_participation": None,
            "listening_skills": None,
            "speaking_duration_seconds": round(max(0.0, speaking_duration_seconds), 1),
            "contribution_count": len(cleaned_turns),
            "word_count": word_count,
            "relevant_contributions": 0,
            "repeated_arguments": 0,
            "avg_relevance_score": None,
            "strengths": [],
            "weaknesses": [
                "Insufficient spoken transcript data was captured during this discussion."
            ],
            "communication_feedback": (
                "No scores were generated because there was not enough speech transcript data to evaluate fairly. "
                "Please enable your microphone (or submit spoken points) and contribute at least 2–3 complete sentences in your next GD."
            ),
            "improvement_suggestions": [
                "Unmute early in the opening 60 seconds to establish your initial viewpoint.",
                "If your browser blocks microphone capture, use the live speech input box to record your points.",
                "Aim for 3–5 concise contributions of 25–45 words each so the rubric can evaluate reasoning and listening.",
            ],
            "recommendations": [
                "Practice delivering a 30-second opening statement in AI Virtual GD mode first.",
                "Verify microphone permissions in your browser settings before joining a live GD room.",
            ],
            "evidence_quotes": [],
            "rubric_breakdown": [
                {"category": "Communication Skills", "score": None, "max_score": 20, "rationale": "Not scored — no spoken transcript available."},
                {"category": "Content Quality", "score": None, "max_score": 20, "rationale": "Not scored — no spoken transcript available."},
                {"category": "Fluency", "score": None, "max_score": 20, "rationale": "Not scored — no spoken transcript available."},
                {"category": "Logical Thinking", "score": None, "max_score": 15, "rationale": "Not scored — no spoken transcript available."},
                {"category": "Team Participation", "score": None, "max_score": 15, "rationale": "Not scored — no spoken transcript available."},
                {"category": "Listening Skills", "score": None, "max_score": 10, "rationale": "Not scored — no spoken transcript available."},
            ],
            "summary": (
                f"Evaluation withheld for {participant_name}: insufficient speech transcript data ({word_count} word(s)). "
                "We never fabricate scores when spoken input is missing."
            ),
        }

    # --- Compute real linguistic, structural, relevance & interaction signals ---
    lower = full_text.lower()
    sents = _sentences(full_text)
    sent_count = max(len(sents), 1)
    avg_sent_len = word_count / sent_count
    unique_words = set(words)
    lexical_div = len(unique_words) / max(word_count, 1)

    # Fillers
    filler_hits = sum(lower.count(fp) for fp in FILLER_PHRASES)
    filler_hits += sum(1 for w in words if w in FILLER_WORDS)
    filler_ratio = filler_hits / max(word_count, 1)

    # Discourse & logical reasoning markers
    discourse_hits = sum(1 for dm in DISCOURSE_MARKERS if dm in lower)
    logic_hits = sum(1 for lm in LOGICAL_MARKERS if lm in lower)
    has_numbers_or_examples = bool(re.search(r"\b(\d+%?|for example|for instance|such as|case study|survey|data|research)\b", lower))

    # Listening / response-to-others signals
    listening_hits = sum(1 for lm in LISTENING_MARKERS if lm in lower)
    speaker_set_others = {
        (t.get("speaker_name") or "").split()[0].lower()
        for t in all_turns
        if (t.get("speaker_name") or "") != participant_name
    }
    referenced_peers = sum(1 for name in speaker_set_others if len(name) >= 3 and name in lower)
    listening_hits += referenced_peers

    # Per-turn relevance & repetition detection
    turn_relevances: List[float] = []
    relevant_turns = 0
    repeated_count = 0
    prior_turn_sets: List[set[str]] = []
    for t in cleaned_turns:
        rel = compute_topic_relevance(topic_title, topic_description, key_points, t["content"])
        turn_relevances.append(rel)
        if rel >= 45.0:
            relevant_turns += 1
        cw = _content_words(t["content"])
        if cw and any(_jaccard(cw, prev) >= 0.58 for prev in prior_turn_sets):
            repeated_count += 1
        prior_turn_sets.append(cw)

    avg_relevance = round(sum(turn_relevances) / len(turn_relevances), 1)
    contribution_count = len(cleaned_turns)
    total_turns_all = max(len(all_turns), 1)
    share_ratio = contribution_count / total_turns_all
    ideal_share = 1.0 / max(total_participants, 2)

    # Speaking duration calibration (if user typed without duration, estimate ~130 WPM)
    effective_duration = speaking_duration_seconds if speaking_duration_seconds > 1.0 else round((word_count / 130.0) * 60.0, 1)
    wpm = round((word_count / max(effective_duration, 1.0)) * 60.0, 1)

    # --- 1. Communication Skills (20 marks) ---
    sent_len_score = 4.0 if 10 <= avg_sent_len <= 24 else 2.5 if 6 <= avg_sent_len <= 32 else 1.2
    comm_raw = (
        6.5
        + sent_len_score
        + min(lexical_div * 6.5, 4.5)
        + min(discourse_hits * 1.1, 3.0)
        + min(word_count / 70.0, 1.0) * 2.0
        - min(filler_ratio * 22.0, 4.0)
    )
    communication = _clamp(comm_raw, 2.0, 20.0)

    # --- 2. Content Quality (20 marks) ---
    cont_raw = (
        4.0
        + (avg_relevance / 100.0) * 9.5
        + (2.5 if has_numbers_or_examples else 0.0)
        + min(len(unique_words - STOPWORDS) / 28.0, 1.0) * 4.0
        - min(repeated_count * 2.2, 5.0)
    )
    content_quality = _clamp(cont_raw, 2.0, 20.0)

    # --- 3. Fluency (20 marks) ---
    pace_bonus = 4.5 if 105 <= wpm <= 165 else 2.8 if 80 <= wpm <= 190 else 1.4
    fluency_raw = (
        8.5
        + pace_bonus
        + min(contribution_count * 1.1, 3.5)
        + min(word_count / 80.0, 1.0) * 3.5
        - min(filler_ratio * 28.0, 6.0)
    )
    fluency = _clamp(fluency_raw, 2.0, 20.0)

    # --- 4. Logical Thinking (15 marks) ---
    logic_raw = (
        3.5
        + min(logic_hits * 1.9, 6.5)
        + (2.5 if has_numbers_or_examples else 0.0)
        + (2.5 if ("however" in lower or "but" in lower or "trade-off" in lower or "balance" in lower or "on the other hand" in lower) else 0.5)
    )
    logical_thinking = _clamp(logic_raw, 1.5, 15.0)

    # --- 5. Team Participation (15 marks) ---
    balance_score = 4.5 if 0.55 * ideal_share <= share_ratio <= 1.75 * ideal_share else 2.8 if share_ratio > 0 else 0.0
    part_raw = (
        2.5
        + min(contribution_count * 2.2, 6.5)
        + balance_score
        + min(effective_duration / 90.0, 1.0) * 1.5
    )
    team_participation = _clamp(part_raw, 1.5, 15.0)

    # --- 6. Listening Skills (10 marks) ---
    listen_raw = (
        2.2
        + min(listening_hits * 1.8, 5.8)
        + (2.0 if contribution_count >= 2 else 0.5)
    )
    listening_skills = _clamp(listen_raw, 1.0, 10.0)

    overall_score = round(
        communication + content_quality + fluency + logical_thinking + team_participation + listening_skills,
        1,
    )

    # --- Evidence-Based Transcript Quotes ---
    evidence_quotes: List[Dict[str, str]] = []
    best_turn = max(zip(cleaned_turns, turn_relevances), key=lambda x: x[1])[0]
    evidence_quotes.append({
        "category": "Content Quality",
        "quote": best_turn["content"][:220],
        "note": f"Highest topic-relevant contribution ({max(turn_relevances):.0f}% relevance).",
    })
    logic_turn = next((t for t in cleaned_turns if any(m in t["content"].lower() for m in LOGICAL_MARKERS)), None)
    if logic_turn and logic_turn is not best_turn:
        evidence_quotes.append({
            "category": "Logical Thinking",
            "quote": logic_turn["content"][:220],
            "note": "Demonstrates structured reasoning using cause-effect or contrasting markers.",
        })
    listen_turn = next((t for t in cleaned_turns if any(m in t["content"].lower() for m in LISTENING_MARKERS)), None)
    if listen_turn:
        evidence_quotes.append({
            "category": "Listening Skills",
            "quote": listen_turn["content"][:220],
            "note": "Actively acknowledges or builds upon another participant's viewpoint.",
        })

    # --- Strengths, Weaknesses, Suggestions, Recommendations ---
    strengths: List[str] = []
    weaknesses: List[str] = []
    suggestions: List[str] = []

    if content_quality >= 14.5:
        strengths.append(f"Strong topic alignment ({avg_relevance}% average relevance across {relevant_turns}/{contribution_count} turns).")
    else:
        weaknesses.append("Some contributions drifted away from the core topic keywords or lacked depth.")
        suggestions.append("Tie every point directly back to the GD topic using a 'Point → Evidence → Impact' structure.")

    if logical_thinking >= 10.5:
        strengths.append("Clear logical structure with reasoning connectors and balanced perspective.")
    else:
        weaknesses.append("Limited explicit reasoning markers or counter-perspective analysis.")
        suggestions.append("Use connectors like 'because', 'therefore', 'however', and 'for example' to sharpen argument flow.")

    if fluency >= 14.5 and filler_hits <= 1:
        strengths.append(f"Smooth, composed fluency (~{wpm:.0f} WPM) with minimal filler words ({filler_hits}).")
    elif filler_hits > 1:
        weaknesses.append(f"Detected {filler_hits} filler words/phrases that softened delivery clarity.")
        suggestions.append("Replace filler words ('um', 'like', 'basically') with a deliberate 1-second silent pause.")

    if listening_skills >= 7.0:
        strengths.append("Demonstrated active listening by referencing peers or responding directly to questions.")
    else:
        weaknesses.append("Few explicit acknowledgments of other speakers' contributions.")
        suggestions.append("Open turns with brief bridges like 'Building on Priya's point...' or 'To address Rohan's concern...'.")

    if team_participation >= 10.5:
        strengths.append(f"Active, balanced team participation ({contribution_count} contributions, {effective_duration:.0f}s speaking time).")
    else:
        weaknesses.append(f"Low participation volume ({contribution_count} turn(s), {word_count} words).")
        suggestions.append("Aim to speak 3–5 times across the opening, middle debate, and summary phases.")

    if repeated_count > 0:
        weaknesses.append(f"Detected {repeated_count} repetitive contribution(s) overlapping earlier points.")
        suggestions.append("Introduce a fresh angle, stakeholder view, or real-world example on each new turn.")

    if not strengths:
        strengths.append("Participated constructively and recorded valid transcript evidence for evaluation.")
    if not weaknesses:
        weaknesses.append("No major weaknesses detected — focus on elevating strategic depth and executive conciseness.")
    if not suggestions:
        suggestions.append("Practice summarizing the group's consensus during the final 45 seconds of a GD.")

    recommendations = [
        "Practice a 30-second 'Thesis + Evidence' opener in AI Virtual GD mode to raise Content Quality.",
        "Challenge yourself to respond to at least one counterargument respectfully using data or an example.",
        "Review your verbatim transcript quotes below to trim filler words and tighten sentence pacing.",
    ]

    comm_feedback = (
        f"Across {contribution_count} spoken turn(s) ({word_count} words in ~{effective_duration:.0f}s, "
        f"estimated pace {wpm:.0f} WPM), your average sentence length was {avg_sent_len:.1f} words with "
        f"{filler_hits} filler word(s) and {discourse_hits} discourse marker(s)."
    )

    rubric_breakdown = [
        {
            "category": "Communication Skills",
            "score": communication,
            "max_score": 20,
            "rationale": f"Avg sentence length: {avg_sent_len:.1f} words, lexical diversity: {lexical_div:.2f}, discourse markers: {discourse_hits}, fillers: {filler_hits}.",
        },
        {
            "category": "Content Quality",
            "score": content_quality,
            "max_score": 20,
            "rationale": f"Average topic relevance: {avg_relevance}%, examples/data present: {'Yes' if has_numbers_or_examples else 'No'}, repeated arguments: {repeated_count}.",
        },
        {
            "category": "Fluency",
            "score": fluency,
            "max_score": 20,
            "rationale": f"Estimated speaking pace: {wpm:.0f} WPM, total spoken words: {word_count}, filler density: {filler_ratio * 100:.1f}%.",
        },
        {
            "category": "Logical Thinking",
            "score": logical_thinking,
            "max_score": 15,
            "rationale": f"Reasoning/contrast markers detected: {logic_hits}, supporting examples/numbers: {'Yes' if has_numbers_or_examples else 'No'}.",
        },
        {
            "category": "Team Participation",
            "score": team_participation,
            "max_score": 15,
            "rationale": f"{contribution_count} turn(s) ({share_ratio * 100:.0f}% of total discussion turns), speaking duration: {effective_duration:.0f}s.",
        },
        {
            "category": "Listening Skills",
            "score": listening_skills,
            "max_score": 10,
            "rationale": f"Active listening phrases & peer name references detected: {listening_hits}.",
        },
    ]

    summary = (
        f"{participant_name} scored {overall_score}/100 based strictly on {word_count} spoken words across "
        f"{contribution_count} contribution(s) ({avg_relevance}% topic relevance). "
        + (
            "Strong placement-ready GD performance!"
            if overall_score >= 78
            else "Solid foundation with clear actionable levers to reach 80+."
            if overall_score >= 58
            else "Focus on structured openings, active peer engagement, and concrete examples."
        )
    )

    return {
        "has_speech_data": True,
        "overall_score": overall_score,
        "communication": communication,
        "content_quality": content_quality,
        "fluency": fluency,
        "logical_thinking": logical_thinking,
        "team_participation": team_participation,
        "listening_skills": listening_skills,
        "speaking_duration_seconds": round(effective_duration, 1),
        "contribution_count": contribution_count,
        "word_count": word_count,
        "relevant_contributions": relevant_turns,
        "repeated_arguments": repeated_count,
        "avg_relevance_score": avg_relevance,
        "strengths": strengths[:4],
        "weaknesses": weaknesses[:4],
        "communication_feedback": comm_feedback,
        "improvement_suggestions": suggestions[:4],
        "recommendations": recommendations,
        "evidence_quotes": evidence_quotes[:4],
        "rubric_breakdown": rubric_breakdown,
        "summary": summary,
    }
