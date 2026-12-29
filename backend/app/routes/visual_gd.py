# AI-Based Placement Training App
# Real-Time Visual Group Discussion (GD) Routes
# - Mode 1: Real Human Video GD (Room Codes, WebRTC Signaling Relay, Live Transcript, Individual Evaluations)
# - Mode 2: Realistic AI Virtual GD (5 Personas, Conversation Memory, Turn-Taking, Live Evaluation)
# - Performance Dashboard & Analytics

import json
import secrets
import string
import threading
import time
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    GDTopic,
    Student,
    VisualGDEvaluation,
    VisualGDParticipant,
    VisualGDRoom,
    VisualGDTranscript,
    VisualGDVirtualSession,
)
from app.schemas import (
    VisualGDAddTranscriptRequest,
    VisualGDAnalyticsOut,
    VisualGDCreateRoomRequest,
    VisualGDEvaluationOut,
    VisualGDEvidenceQuote,
    VisualGDHeartbeatOut,
    VisualGDHeartbeatRequest,
    VisualGDJoinRoomRequest,
    VisualGDParticipantOut,
    VisualGDPersonaOut,
    VisualGDRoomOut,
    VisualGDRubricItem,
    VisualGDSignalMessage,
    VisualGDSignalSendRequest,
    VisualGDTranscriptOut,
    VisualGDTurnResponse,
    VisualGDUserTurnRequest,
    VisualGDVirtualSessionOut,
    VisualGDVirtualStartRequest,
)
from app.security import get_current_student
from app.visual_gd_engine import (
    AI_PERSONAS,
    compute_topic_relevance,
    evaluate_visual_gd_participant,
    generate_ai_turn,
    generate_moderator_intro,
)

router = APIRouter()

# In-memory WebRTC signaling queue (thread-safe, zero external broker/websockets required)
# Maps room_code -> peer_id -> list[VisualGDSignalMessage dicts]
_signal_lock = threading.Lock()
_signal_queues: Dict[str, Dict[str, List[Dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
_signal_timestamps: Dict[str, float] = {}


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


def _generate_room_code(db: Session) -> str:
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    for _ in range(20):
        code = "".join(secrets.choice(alphabet) for _ in range(6))
        if not db.query(VisualGDRoom).filter(VisualGDRoom.room_code == code).first():
            return code
    return "GD" + "".join(secrets.choice(string.digits) for _ in range(4))


def _enqueue_signal(room_code: str, to_peer_id: str, msg: Dict[str, Any]) -> None:
    with _signal_lock:
        _signal_queues[room_code][to_peer_id].append(msg)
        _signal_timestamps[room_code] = time.time()


def _broadcast_signal(room_code: str, exclude_peer_id: str, msg: Dict[str, Any], peer_ids: List[str]) -> None:
    with _signal_lock:
        for pid in peer_ids:
            if pid != exclude_peer_id:
                _signal_queues[room_code][pid].append(dict(msg, to_peer_id=pid))
        _signal_timestamps[room_code] = time.time()


def _drain_signals(room_code: str, peer_id: str) -> List[VisualGDSignalMessage]:
    with _signal_lock:
        msgs = _signal_queues.get(room_code, {}).pop(peer_id, [])
    return [VisualGDSignalMessage(**m) for m in msgs]


def _resolve_topic(
    db: Session,
    topic_id: Optional[int],
    custom_topic: Optional[str],
    custom_description: Optional[str],
) -> tuple[Optional[int], str, str, str, List[str]]:
    if topic_id:
        topic = db.query(GDTopic).filter(GDTopic.id == topic_id).first()
        if not topic:
            raise HTTPException(status_code=404, detail="Selected GD topic not found.")
        return (
            topic.id,
            topic.topic,
            topic.description or "",
            topic.category or "General",
            _loads_list(topic.key_points),
        )
    if custom_topic and custom_topic.strip():
        return (
            None,
            custom_topic.strip(),
            (custom_description or "").strip() or "Open placement group discussion evaluating multiple stakeholder perspectives.",
            "Custom",
            [],
        )
    # Fallback to first seeded GD topic
    first = db.query(GDTopic).order_by(GDTopic.id).first()
    if first:
        return (first.id, first.topic, first.description or "", first.category or "General", _loads_list(first.key_points))
    return (None, "AI in Education: Aid or Crutch?", "Discuss the impact of AI tools on student learning.", "Technology", ["Personalized learning", "Critical thinking", "Integrity"])


def _serialize_transcript(t: VisualGDTranscript) -> VisualGDTranscriptOut:
    return VisualGDTranscriptOut(
        id=t.id,
        speaker_id=t.speaker_id,
        speaker_name=t.speaker_name,
        speaker_role=t.speaker_role,
        content=t.content,
        intent_tag=t.intent_tag or "contribution",
        duration_seconds=round(t.duration_seconds or 0.0, 1),
        relevance_score=round(t.relevance_score or 0.0, 1),
        created_at=t.created_at,
    )


def _serialize_participant(p: VisualGDParticipant) -> VisualGDParticipantOut:
    return VisualGDParticipantOut(
        peer_id=p.peer_id,
        student_id=p.student_id,
        display_name=p.display_name,
        is_host=p.is_host,
        is_muted=p.is_muted,
        camera_on=p.camera_on,
        is_speaking=p.is_speaking,
        speaking_seconds=round(p.speaking_seconds or 0.0, 1),
        turn_count=p.turn_count or 0,
    )


def _serialize_room(db: Session, room: VisualGDRoom, your_peer_id: Optional[str] = None) -> VisualGDRoomOut:
    active_participants = (
        db.query(VisualGDParticipant)
        .filter(
            VisualGDParticipant.room_id == room.id,
            VisualGDParticipant.left_at.is_(None),
        )
        .order_by(VisualGDParticipant.joined_at.asc())
        .all()
    )
    transcripts = (
        db.query(VisualGDTranscript)
        .filter(VisualGDTranscript.room_id == room.id)
        .order_by(VisualGDTranscript.created_at.asc(), VisualGDTranscript.id.asc())
        .all()
    )
    return VisualGDRoomOut(
        room_code=room.room_code,
        topic_title=room.topic_title,
        topic_description=room.topic_description or "",
        category=room.category or "General",
        key_points=_loads_list(room.key_points),
        status=room.status,
        max_participants=room.max_participants,
        target_duration_seconds=room.target_duration_seconds,
        host_student_id=room.host_student_id,
        started_at=room.started_at,
        ended_at=room.ended_at,
        participants=[_serialize_participant(p) for p in active_participants],
        transcripts=[_serialize_transcript(t) for t in transcripts],
        your_peer_id=your_peer_id,
    )


def _serialize_evaluation(ev: VisualGDEvaluation) -> VisualGDEvaluationOut:
    return VisualGDEvaluationOut(
        id=ev.id,
        mode=ev.mode,
        room_id=ev.room_id,
        virtual_session_id=ev.virtual_session_id,
        participant_name=ev.participant_name,
        topic_title=ev.topic_title,
        has_speech_data=ev.has_speech_data,
        overall_score=ev.overall_score,
        communication=ev.communication,
        content_quality=ev.content_quality,
        fluency=ev.fluency,
        logical_thinking=ev.logical_thinking,
        team_participation=ev.team_participation,
        listening_skills=ev.listening_skills,
        speaking_duration_seconds=round(ev.speaking_duration_seconds or 0.0, 1),
        contribution_count=ev.contribution_count or 0,
        word_count=ev.word_count or 0,
        relevant_contributions=ev.relevant_contributions or 0,
        repeated_arguments=ev.repeated_arguments or 0,
        avg_relevance_score=ev.avg_relevance_score,
        strengths=_loads_list(ev.strengths),
        weaknesses=_loads_list(ev.weaknesses),
        communication_feedback=ev.communication_feedback or "",
        improvement_suggestions=_loads_list(ev.improvement_suggestions),
        recommendations=_loads_list(ev.recommendations),
        evidence_quotes=[VisualGDEvidenceQuote(**q) for q in _loads_list(ev.evidence_quotes)],
        rubric_breakdown=[VisualGDRubricItem(**r) for r in _loads_list(ev.rubric_breakdown)],
        summary=ev.summary or "",
        created_at=ev.created_at,
    )


def _save_evaluation(
    db: Session,
    *,
    student_id: Optional[int],
    mode: str,
    room_id: Optional[int],
    virtual_session_id: Optional[int],
    participant_name: str,
    topic_title: str,
    result: Dict[str, Any],
) -> VisualGDEvaluation:
    ev = VisualGDEvaluation(
        student_id=student_id,
        mode=mode,
        room_id=room_id,
        virtual_session_id=virtual_session_id,
        participant_name=participant_name,
        topic_title=topic_title,
        has_speech_data=result["has_speech_data"],
        overall_score=result["overall_score"],
        communication=result["communication"],
        content_quality=result["content_quality"],
        fluency=result["fluency"],
        logical_thinking=result["logical_thinking"],
        team_participation=result["team_participation"],
        listening_skills=result["listening_skills"],
        speaking_duration_seconds=result["speaking_duration_seconds"],
        contribution_count=result["contribution_count"],
        word_count=result["word_count"],
        relevant_contributions=result["relevant_contributions"],
        repeated_arguments=result["repeated_arguments"],
        avg_relevance_score=result["avg_relevance_score"],
        strengths=json.dumps(result["strengths"]),
        weaknesses=json.dumps(result["weaknesses"]),
        communication_feedback=result["communication_feedback"],
        improvement_suggestions=json.dumps(result["improvement_suggestions"]),
        recommendations=json.dumps(result["recommendations"]),
        evidence_quotes=json.dumps(result["evidence_quotes"]),
        rubric_breakdown=json.dumps(result["rubric_breakdown"]),
        summary=result["summary"],
    )
    db.add(ev)
    db.flush()
    return ev


# ============================================================
# SHARED: PERSONAS
# ============================================================

@router.get("/personas", response_model=List[VisualGDPersonaOut])
def get_personas():
    return [VisualGDPersonaOut(**p) for p in AI_PERSONAS]


# ============================================================
# MODE 1: REAL HUMAN VIDEO GROUP DISCUSSION ROOMS
# ============================================================

@router.post("/rooms", response_model=VisualGDRoomOut)
def create_room(
    payload: VisualGDCreateRoomRequest,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    topic_id, title, desc, category, key_points = _resolve_topic(
        db, payload.topic_id, payload.custom_topic, payload.custom_description
    )
    room_code = _generate_room_code(db)
    room = VisualGDRoom(
        room_code=room_code,
        host_student_id=current_student.id,
        topic_id=topic_id,
        topic_title=title,
        topic_description=desc,
        category=category,
        key_points=json.dumps(key_points),
        status="waiting",
        max_participants=payload.max_participants,
        target_duration_seconds=payload.target_duration_minutes * 60,
    )
    db.add(room)
    db.flush()

    peer_id = f"peer_{uuid.uuid4().hex[:12]}"
    participant = VisualGDParticipant(
        room_id=room.id,
        student_id=current_student.id,
        peer_id=peer_id,
        display_name=(payload.display_name or current_student.name).strip()[:120],
        is_host=True,
        is_muted=False,
        camera_on=True,
    )
    db.add(participant)
    db.commit()
    db.refresh(room)
    return _serialize_room(db, room, your_peer_id=peer_id)


@router.get("/rooms/{room_code}", response_model=VisualGDRoomOut)
def get_room(
    room_code: str,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    code = room_code.strip().upper()
    room = db.query(VisualGDRoom).filter(VisualGDRoom.room_code == code).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room code not found.")
    return _serialize_room(db, room)


@router.post("/rooms/{room_code}/join", response_model=VisualGDRoomOut)
def join_room(
    room_code: str,
    payload: VisualGDJoinRoomRequest,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    code = room_code.strip().upper()
    room = db.query(VisualGDRoom).filter(VisualGDRoom.room_code == code).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found. Double-check the room code.")
    if room.status == "ended":
        raise HTTPException(status_code=400, detail="This GD room has already ended.")

    active = (
        db.query(VisualGDParticipant)
        .filter(VisualGDParticipant.room_id == room.id, VisualGDParticipant.left_at.is_(None))
        .all()
    )

    # Re-use existing active slot if same student reconnects
    existing = next((p for p in active if p.student_id == current_student.id), None)
    if existing:
        existing.is_muted = payload.is_muted
        existing.camera_on = payload.camera_on
        existing.last_seen_at = _utcnow()
        if payload.display_name:
            existing.display_name = payload.display_name.strip()[:120]
        db.commit()
        return _serialize_room(db, room, your_peer_id=existing.peer_id)

    if len(active) >= room.max_participants:
        raise HTTPException(status_code=400, detail=f"Room is full ({room.max_participants}/{room.max_participants} participants).")

    peer_id = f"peer_{uuid.uuid4().hex[:12]}"
    display_name = (payload.display_name or current_student.name).strip()[:120]
    participant = VisualGDParticipant(
        room_id=room.id,
        student_id=current_student.id,
        peer_id=peer_id,
        display_name=display_name,
        is_host=(room.host_student_id == current_student.id),
        is_muted=payload.is_muted,
        camera_on=payload.camera_on,
    )
    db.add(participant)
    db.commit()

    # Notify existing peers so they initiate WebRTC handshake
    _broadcast_signal(
        code,
        exclude_peer_id=peer_id,
        msg={
            "from_peer_id": peer_id,
            "signal_type": "peer-joined",
            "payload": {"display_name": display_name, "is_muted": payload.is_muted, "camera_on": payload.camera_on},
        },
        peer_ids=[p.peer_id for p in active],
    )
    return _serialize_room(db, room, your_peer_id=peer_id)


@router.post("/rooms/{room_code}/heartbeat", response_model=VisualGDHeartbeatOut)
def room_heartbeat(
    room_code: str,
    payload: VisualGDHeartbeatRequest,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    code = room_code.strip().upper()
    room = db.query(VisualGDRoom).filter(VisualGDRoom.room_code == code).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found.")

    participant = (
        db.query(VisualGDParticipant)
        .filter(VisualGDParticipant.room_id == room.id, VisualGDParticipant.peer_id == payload.peer_id)
        .first()
    )
    if participant:
        participant.is_muted = payload.is_muted
        participant.camera_on = payload.camera_on
        participant.is_speaking = payload.is_speaking and not payload.is_muted
        if payload.speaking_delta_seconds > 0 and room.status == "active" and not payload.is_muted:
            participant.speaking_seconds = (participant.speaking_seconds or 0.0) + payload.speaking_delta_seconds
        participant.last_seen_at = _utcnow()
        db.commit()

    signals = _drain_signals(code, payload.peer_id)
    return VisualGDHeartbeatOut(room=_serialize_room(db, room, your_peer_id=payload.peer_id), signals=signals)


@router.post("/rooms/{room_code}/signal")
def send_webrtc_signal(
    room_code: str,
    payload: VisualGDSignalSendRequest,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    code = room_code.strip().upper()
    _enqueue_signal(
        code,
        payload.to_peer_id,
        {
            "from_peer_id": payload.from_peer_id,
            "to_peer_id": payload.to_peer_id,
            "signal_type": payload.signal_type,
            "payload": payload.payload,
        },
    )
    return {"ok": True}


@router.post("/rooms/{room_code}/transcript", response_model=VisualGDTranscriptOut)
def add_room_transcript(
    room_code: str,
    payload: VisualGDAddTranscriptRequest,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    code = room_code.strip().upper()
    room = db.query(VisualGDRoom).filter(VisualGDRoom.room_code == code).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found.")

    participant = (
        db.query(VisualGDParticipant)
        .filter(VisualGDParticipant.room_id == room.id, VisualGDParticipant.peer_id == payload.peer_id)
        .first()
    )
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found in this room.")

    key_points = _loads_list(room.key_points)
    relevance = compute_topic_relevance(room.topic_title, room.topic_description or "", key_points, payload.content)
    duration = payload.duration_seconds if payload.duration_seconds > 0 else round(len(payload.content.split()) / 2.2, 1)

    t = VisualGDTranscript(
        room_id=room.id,
        speaker_id=participant.peer_id,
        speaker_name=participant.display_name,
        speaker_role="human",
        content=payload.content.strip(),
        intent_tag="contribution",
        duration_seconds=duration,
        relevance_score=relevance,
    )
    db.add(t)
    participant.turn_count = (participant.turn_count or 0) + 1
    if payload.duration_seconds > 0:
        participant.speaking_seconds = max(participant.speaking_seconds or 0.0, 0.0) + payload.duration_seconds
    db.commit()
    db.refresh(t)
    return _serialize_transcript(t)


@router.post("/rooms/{room_code}/start", response_model=VisualGDRoomOut)
def start_room_gd(
    room_code: str,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    code = room_code.strip().upper()
    room = db.query(VisualGDRoom).filter(VisualGDRoom.room_code == code).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found.")
    if room.host_student_id != current_student.id:
        raise HTTPException(status_code=403, detail="Only the room host can start the discussion.")

    room.status = "active"
    room.started_at = _utcnow()
    db.commit()

    active = db.query(VisualGDParticipant).filter(VisualGDParticipant.room_id == room.id, VisualGDParticipant.left_at.is_(None)).all()
    _broadcast_signal(
        code,
        exclude_peer_id="",
        msg={"from_peer_id": "system", "signal_type": "state-changed", "payload": {"status": "active"}},
        peer_ids=[p.peer_id for p in active],
    )
    return _serialize_room(db, room)


@router.post("/rooms/{room_code}/end", response_model=List[VisualGDEvaluationOut])
def end_room_gd(
    room_code: str,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    code = room_code.strip().upper()
    room = db.query(VisualGDRoom).filter(VisualGDRoom.room_code == code).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found.")

    if room.status == "ended":
        existing_evs = db.query(VisualGDEvaluation).filter(VisualGDEvaluation.room_id == room.id).all()
        return [_serialize_evaluation(ev) for ev in existing_evs]

    room.status = "ended"
    room.ended_at = _utcnow()
    key_points = _loads_list(room.key_points)

    all_participants = db.query(VisualGDParticipant).filter(VisualGDParticipant.room_id == room.id).all()
    all_transcripts = (
        db.query(VisualGDTranscript)
        .filter(VisualGDTranscript.room_id == room.id)
        .order_by(VisualGDTranscript.created_at.asc())
        .all()
    )
    all_turn_dicts = [
        {"speaker_id": t.speaker_id, "speaker_name": t.speaker_name, "content": t.content, "duration_seconds": t.duration_seconds}
        for t in all_transcripts
    ]

    created_evs: List[VisualGDEvaluation] = []
    for p in all_participants:
        p_turns = [t for t in all_turn_dicts if t["speaker_id"] == p.peer_id]
        result = evaluate_visual_gd_participant(
            participant_name=p.display_name,
            topic_title=room.topic_title,
            topic_description=room.topic_description or "",
            key_points=key_points,
            participant_turns=p_turns,
            all_turns=all_turn_dicts,
            speaking_duration_seconds=p.speaking_seconds or 0.0,
            total_participants=len(all_participants),
        )
        ev = _save_evaluation(
            db,
            student_id=p.student_id,
            mode="human_video",
            room_id=room.id,
            virtual_session_id=None,
            participant_name=p.display_name,
            topic_title=room.topic_title,
            result=result,
        )
        created_evs.append(ev)

    db.commit()
    for ev in created_evs:
        db.refresh(ev)

    _broadcast_signal(
        code,
        exclude_peer_id="",
        msg={"from_peer_id": "system", "signal_type": "state-changed", "payload": {"status": "ended"}},
        peer_ids=[p.peer_id for p in all_participants if p.left_at is None],
    )
    return [_serialize_evaluation(ev) for ev in created_evs]


@router.get("/rooms/{room_code}/evaluations", response_model=List[VisualGDEvaluationOut])
def get_room_evaluations(
    room_code: str,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    code = room_code.strip().upper()
    room = db.query(VisualGDRoom).filter(VisualGDRoom.room_code == code).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found.")
    evs = (
        db.query(VisualGDEvaluation)
        .filter(VisualGDEvaluation.room_id == room.id)
        .order_by(VisualGDEvaluation.id.asc())
        .all()
    )
    return [_serialize_evaluation(ev) for ev in evs]


@router.post("/rooms/{room_code}/leave")
def leave_room(
    room_code: str,
    peer_id: str = Query(...),
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    code = room_code.strip().upper()
    room = db.query(VisualGDRoom).filter(VisualGDRoom.room_code == code).first()
    if not room:
        return {"ok": True}

    participant = (
        db.query(VisualGDParticipant)
        .filter(VisualGDParticipant.room_id == room.id, VisualGDParticipant.peer_id == peer_id)
        .first()
    )
    if participant:
        participant.left_at = _utcnow()
        participant.is_speaking = False
        db.commit()

    active = (
        db.query(VisualGDParticipant)
        .filter(VisualGDParticipant.room_id == room.id, VisualGDParticipant.left_at.is_(None))
        .all()
    )
    _broadcast_signal(
        code,
        exclude_peer_id=peer_id,
        msg={"from_peer_id": peer_id, "signal_type": "peer-left", "payload": {}},
        peer_ids=[p.peer_id for p in active],
    )
    return {"ok": True}


# ============================================================
# MODE 2: REALISTIC AI VIRTUAL GROUP DISCUSSION
# ============================================================

@router.post("/virtual/start", response_model=VisualGDVirtualSessionOut)
def start_virtual_gd(
    payload: VisualGDVirtualStartRequest,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    topic_id, title, desc, category, key_points = _resolve_topic(
        db, payload.topic_id, payload.custom_topic, payload.custom_description
    )
    session = VisualGDVirtualSession(
        student_id=current_student.id,
        topic_id=topic_id,
        topic_title=title,
        topic_description=desc,
        category=category,
        key_points=json.dumps(key_points),
        status="active",
        target_duration_seconds=payload.target_duration_minutes * 60,
        current_phase="opening",
        conversation_memory=json.dumps({"persona_counts": {"meera": 1}, "user_turns": 0, "used_templates": []}),
    )
    db.add(session)
    db.flush()

    intro = generate_moderator_intro(title, desc, key_points, current_student.name)
    intro_persona = intro["persona"]
    intro_t = VisualGDTranscript(
        virtual_session_id=session.id,
        speaker_id=intro_persona["id"],
        speaker_name=intro_persona["name"],
        speaker_role=intro_persona["role"],
        content=intro["content"],
        intent_tag=intro["intent_tag"],
        duration_seconds=round(len(intro["content"].split()) / 2.3, 1),
        relevance_score=compute_topic_relevance(title, desc, key_points, intro["content"]),
    )
    db.add(intro_t)
    session.total_turns = 1
    db.commit()
    db.refresh(session)
    db.refresh(intro_t)

    return VisualGDVirtualSessionOut(
        id=session.id,
        topic_title=session.topic_title,
        topic_description=session.topic_description or "",
        category=session.category or "General",
        key_points=key_points,
        status=session.status,
        target_duration_seconds=session.target_duration_seconds,
        speaking_seconds=0.0,
        user_turns=0,
        total_turns=1,
        current_phase=session.current_phase,
        personas=[VisualGDPersonaOut(**p) for p in AI_PERSONAS],
        transcripts=[_serialize_transcript(intro_t)],
        created_at=session.created_at,
    )


@router.post("/virtual/{session_id}/next-turn", response_model=VisualGDTurnResponse)
def virtual_next_ai_turn(
    session_id: int,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    session = (
        db.query(VisualGDVirtualSession)
        .filter(VisualGDVirtualSession.id == session_id, VisualGDVirtualSession.student_id == current_student.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Virtual GD session not found.")
    if session.status == "ended":
        raise HTTPException(status_code=400, detail="This session has already ended.")

    history_rows = (
        db.query(VisualGDTranscript)
        .filter(VisualGDTranscript.virtual_session_id == session.id)
        .order_by(VisualGDTranscript.created_at.asc(), VisualGDTranscript.id.asc())
        .all()
    )
    recent_dicts = [
        {"speaker_id": r.speaker_id, "speaker_name": r.speaker_name, "speaker_role": r.speaker_role, "content": r.content}
        for r in history_rows
    ]
    memory = _loads_dict(session.conversation_memory)
    key_points = _loads_list(session.key_points)

    ai_res = generate_ai_turn(
        topic_title=session.topic_title,
        topic_description=session.topic_description or "",
        key_points=key_points,
        student_name=current_student.name,
        recent_turns=recent_dicts,
        memory=memory,
        user_last_text=None,
    )
    persona = ai_res["persona"]
    ai_t = VisualGDTranscript(
        virtual_session_id=session.id,
        speaker_id=persona["id"],
        speaker_name=persona["name"],
        speaker_role=persona["role"],
        content=ai_res["content"],
        intent_tag=ai_res["intent_tag"],
        duration_seconds=round(len(ai_res["content"].split()) / 2.3, 1),
        relevance_score=compute_topic_relevance(session.topic_title, session.topic_description or "", key_points, ai_res["content"]),
    )
    db.add(ai_t)
    session.total_turns = (session.total_turns or 0) + 1
    session.current_phase = ai_res["next_phase"]
    session.conversation_memory = json.dumps(ai_res["memory"])
    db.commit()
    db.refresh(ai_t)

    progress = round(min(100.0, (session.total_turns / 14.0) * 100), 1)
    return VisualGDTurnResponse(
        ai_transcript=_serialize_transcript(ai_t),
        ai_persona_id=persona["id"],
        current_phase=session.current_phase,
        prompt_user=ai_res["prompt_user"],
        speaking_seconds=round(session.speaking_seconds or 0.0, 1),
        user_turns=session.user_turns or 0,
        total_turns=session.total_turns or 0,
        discussion_progress=progress,
    )


@router.post("/virtual/{session_id}/user-turn", response_model=VisualGDTurnResponse)
def virtual_user_turn(
    session_id: int,
    payload: VisualGDUserTurnRequest,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    session = (
        db.query(VisualGDVirtualSession)
        .filter(VisualGDVirtualSession.id == session_id, VisualGDVirtualSession.student_id == current_student.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Virtual GD session not found.")
    if session.status == "ended":
        raise HTTPException(status_code=400, detail="This session has already ended.")

    key_points = _loads_list(session.key_points)
    user_text = payload.content.strip()
    user_rel = compute_topic_relevance(session.topic_title, session.topic_description or "", key_points, user_text)
    user_dur = payload.duration_seconds if payload.duration_seconds > 0 else round(len(user_text.split()) / 2.2, 1)

    user_t = VisualGDTranscript(
        virtual_session_id=session.id,
        speaker_id=f"user_{current_student.id}",
        speaker_name=current_student.name,
        speaker_role="user",
        content=user_text,
        intent_tag="contribution",
        duration_seconds=user_dur,
        relevance_score=user_rel,
    )
    db.add(user_t)
    db.flush()

    session.user_turns = (session.user_turns or 0) + 1
    session.total_turns = (session.total_turns or 0) + 1
    session.speaking_seconds = (session.speaking_seconds or 0.0) + user_dur

    history_rows = (
        db.query(VisualGDTranscript)
        .filter(VisualGDTranscript.virtual_session_id == session.id)
        .order_by(VisualGDTranscript.created_at.asc(), VisualGDTranscript.id.asc())
        .all()
    )
    recent_dicts = [
        {"speaker_id": r.speaker_id, "speaker_name": r.speaker_name, "speaker_role": r.speaker_role, "content": r.content}
        for r in history_rows
    ]
    memory = _loads_dict(session.conversation_memory)
    memory["user_turns"] = session.user_turns

    ai_res = generate_ai_turn(
        topic_title=session.topic_title,
        topic_description=session.topic_description or "",
        key_points=key_points,
        student_name=current_student.name,
        recent_turns=recent_dicts,
        memory=memory,
        user_last_text=user_text,
    )
    persona = ai_res["persona"]
    ai_t = VisualGDTranscript(
        virtual_session_id=session.id,
        speaker_id=persona["id"],
        speaker_name=persona["name"],
        speaker_role=persona["role"],
        content=ai_res["content"],
        intent_tag=ai_res["intent_tag"],
        duration_seconds=round(len(ai_res["content"].split()) / 2.3, 1),
        relevance_score=compute_topic_relevance(session.topic_title, session.topic_description or "", key_points, ai_res["content"]),
    )
    db.add(ai_t)
    session.total_turns = (session.total_turns or 0) + 1
    session.current_phase = ai_res["next_phase"]
    session.conversation_memory = json.dumps(ai_res["memory"])
    db.commit()
    db.refresh(user_t)
    db.refresh(ai_t)

    progress = round(min(100.0, (session.total_turns / 14.0) * 100), 1)
    return VisualGDTurnResponse(
        user_transcript=_serialize_transcript(user_t),
        ai_transcript=_serialize_transcript(ai_t),
        ai_persona_id=persona["id"],
        current_phase=session.current_phase,
        prompt_user=ai_res["prompt_user"],
        speaking_seconds=round(session.speaking_seconds or 0.0, 1),
        user_turns=session.user_turns or 0,
        total_turns=session.total_turns or 0,
        discussion_progress=progress,
    )


@router.post("/virtual/{session_id}/end", response_model=VisualGDEvaluationOut)
def end_virtual_gd(
    session_id: int,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    session = (
        db.query(VisualGDVirtualSession)
        .filter(VisualGDVirtualSession.id == session_id, VisualGDVirtualSession.student_id == current_student.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Virtual GD session not found.")

    if session.status == "ended":
        existing_ev = (
            db.query(VisualGDEvaluation)
            .filter(VisualGDEvaluation.virtual_session_id == session.id)
            .first()
        )
        if existing_ev:
            return _serialize_evaluation(existing_ev)

    session.status = "ended"
    session.ended_at = _utcnow()

    all_transcripts = (
        db.query(VisualGDTranscript)
        .filter(VisualGDTranscript.virtual_session_id == session.id)
        .order_by(VisualGDTranscript.created_at.asc())
        .all()
    )
    all_turn_dicts = [
        {"speaker_id": t.speaker_id, "speaker_name": t.speaker_name, "speaker_role": t.speaker_role, "content": t.content, "duration_seconds": t.duration_seconds}
        for t in all_transcripts
    ]
    user_turns = [t for t in all_turn_dicts if t["speaker_role"] == "user"]

    result = evaluate_visual_gd_participant(
        participant_name=current_student.name,
        topic_title=session.topic_title,
        topic_description=session.topic_description or "",
        key_points=_loads_list(session.key_points),
        participant_turns=user_turns,
        all_turns=all_turn_dicts,
        speaking_duration_seconds=session.speaking_seconds or 0.0,
        total_participants=5,
    )
    ev = _save_evaluation(
        db,
        student_id=current_student.id,
        mode="ai_virtual",
        room_id=None,
        virtual_session_id=session.id,
        participant_name=current_student.name,
        topic_title=session.topic_title,
        result=result,
    )
    db.commit()
    db.refresh(ev)
    return _serialize_evaluation(ev)


# ============================================================
# PERFORMANCE DASHBOARD & ANALYTICS
# ============================================================

@router.get("/evaluations", response_model=List[VisualGDEvaluationOut])
def list_evaluations(
    limit: int = Query(default=30, ge=1, le=100),
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(VisualGDEvaluation)
        .filter(VisualGDEvaluation.student_id == current_student.id)
        .order_by(VisualGDEvaluation.created_at.desc(), VisualGDEvaluation.id.desc())
        .limit(limit)
        .all()
    )
    return [_serialize_evaluation(r) for r in rows]


@router.get("/evaluations/{eval_id}", response_model=VisualGDEvaluationOut)
def get_evaluation_detail(
    eval_id: int,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    ev = (
        db.query(VisualGDEvaluation)
        .filter(VisualGDEvaluation.id == eval_id, VisualGDEvaluation.student_id == current_student.id)
        .first()
    )
    if not ev:
        raise HTTPException(status_code=404, detail="Evaluation report not found.")
    return _serialize_evaluation(ev)


@router.get("/analytics", response_model=VisualGDAnalyticsOut)
def get_visual_gd_analytics(
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(VisualGDEvaluation)
        .filter(VisualGDEvaluation.student_id == current_student.id)
        .order_by(VisualGDEvaluation.created_at.desc(), VisualGDEvaluation.id.desc())
        .all()
    )
    scored = [r for r in rows if r.has_speech_data and r.overall_score is not None]
    n = len(scored)

    if n == 0:
        return VisualGDAnalyticsOut(
            total_evaluations=len(rows),
            evaluated_with_speech=0,
            avg_overall=0.0,
            best_overall=0.0,
            total_speaking_seconds=round(sum(r.speaking_duration_seconds or 0.0 for r in rows), 1),
            total_contributions=sum(r.contribution_count or 0 for r in rows),
            category_averages={
                "communication": 0.0,
                "content_quality": 0.0,
                "fluency": 0.0,
                "logical_thinking": 0.0,
                "team_participation": 0.0,
                "listening_skills": 0.0,
            },
            trend=[],
            recent_evaluations=[_serialize_evaluation(r) for r in rows[:10]],
        )

    trend = [
        {
            "id": r.id,
            "label": (r.topic_title[:18] + "...") if len(r.topic_title) > 18 else r.topic_title,
            "score": r.overall_score,
            "mode": r.mode,
            "date": r.created_at.strftime("%b %d") if r.created_at else "",
        }
        for r in reversed(scored[:10])
    ]

    return VisualGDAnalyticsOut(
        total_evaluations=len(rows),
        evaluated_with_speech=n,
        avg_overall=round(sum(r.overall_score for r in scored) / n, 1),
        best_overall=round(max(r.overall_score for r in scored), 1),
        total_speaking_seconds=round(sum(r.speaking_duration_seconds or 0.0 for r in rows), 1),
        total_contributions=sum(r.contribution_count or 0 for r in rows),
        category_averages={
            "communication": round(sum(r.communication or 0.0 for r in scored) / n, 1),
            "content_quality": round(sum(r.content_quality or 0.0 for r in scored) / n, 1),
            "fluency": round(sum(r.fluency or 0.0 for r in scored) / n, 1),
            "logical_thinking": round(sum(r.logical_thinking or 0.0 for r in scored) / n, 1),
            "team_participation": round(sum(r.team_participation or 0.0 for r in scored) / n, 1),
            "listening_skills": round(sum(r.listening_skills or 0.0 for r in scored) / n, 1),
        },
        trend=trend,
        recent_evaluations=[_serialize_evaluation(r) for r in rows[:12]],
    )
