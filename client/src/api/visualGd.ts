import { apiRequest } from './client';

export interface VisualGDPersona {
  id: string;
  name: string;
  role: 'moderator' | 'ai' | string;
  title: string;
  personality: string;
  stance_style: string;
  avatar_url: string;
  accent_color: string;
  voice_gender: string;
  voice_pitch: number;
  voice_rate: number;
  voice_lang_hints: string[];
}

export interface VisualGDTranscript {
  id: number;
  speaker_id: string;
  speaker_name: string;
  speaker_role: string;
  content: string;
  intent_tag: string;
  duration_seconds: number;
  relevance_score: number;
  created_at?: string;
}

export interface VisualGDParticipant {
  peer_id: string;
  student_id?: number | null;
  display_name: string;
  is_host: boolean;
  is_muted: boolean;
  camera_on: boolean;
  is_speaking: boolean;
  speaking_seconds: number;
  turn_count: number;
}

export interface VisualGDRoom {
  room_code: string;
  topic_title: string;
  topic_description: string;
  category: string;
  key_points: string[];
  status: 'waiting' | 'active' | 'ended' | string;
  max_participants: number;
  target_duration_seconds: number;
  host_student_id: number;
  started_at?: string | null;
  ended_at?: string | null;
  participants: VisualGDParticipant[];
  transcripts: VisualGDTranscript[];
  your_peer_id?: string | null;
}

export interface VisualGDSignalMessage {
  from_peer_id: string;
  to_peer_id?: string | null;
  signal_type: 'offer' | 'answer' | 'ice-candidate' | 'peer-joined' | 'peer-left' | 'state-changed' | string;
  payload: Record<string, unknown>;
}

export interface VisualGDHeartbeatResponse {
  room: VisualGDRoom;
  signals: VisualGDSignalMessage[];
}

export interface VisualGDVirtualSession {
  id: number;
  topic_title: string;
  topic_description: string;
  category: string;
  key_points: string[];
  status: string;
  target_duration_seconds: number;
  speaking_seconds: number;
  user_turns: number;
  total_turns: number;
  current_phase: string;
  personas: VisualGDPersona[];
  transcripts: VisualGDTranscript[];
  created_at?: string;
}

export interface VisualGDTurnResponse {
  user_transcript?: VisualGDTranscript | null;
  ai_transcript?: VisualGDTranscript | null;
  ai_persona_id?: string | null;
  current_phase: string;
  prompt_user: boolean;
  speaking_seconds: number;
  user_turns: number;
  total_turns: number;
  discussion_progress: number;
}

export interface VisualGDEvidenceQuote {
  category: string;
  quote: string;
  note: string;
}

export interface VisualGDRubricItem {
  category: string;
  score?: number | null;
  max_score: number;
  rationale: string;
}

export interface VisualGDEvaluation {
  id: number;
  mode: 'human_video' | 'ai_virtual' | string;
  room_id?: number | null;
  virtual_session_id?: number | null;
  participant_name: string;
  topic_title: string;
  has_speech_data: boolean;
  overall_score?: number | null;
  communication?: number | null;
  content_quality?: number | null;
  fluency?: number | null;
  logical_thinking?: number | null;
  team_participation?: number | null;
  listening_skills?: number | null;
  speaking_duration_seconds: number;
  contribution_count: number;
  word_count: number;
  relevant_contributions: number;
  repeated_arguments: number;
  avg_relevance_score?: number | null;
  strengths: string[];
  weaknesses: string[];
  communication_feedback: string;
  improvement_suggestions: string[];
  recommendations: string[];
  evidence_quotes: VisualGDEvidenceQuote[];
  rubric_breakdown: VisualGDRubricItem[];
  summary: string;
  created_at?: string;
}

export interface VisualGDAnalytics {
  total_evaluations: number;
  evaluated_with_speech: number;
  avg_overall: number;
  best_overall: number;
  total_speaking_seconds: number;
  total_contributions: number;
  category_averages: Record<string, number>;
  trend: { id: number; label: string; score: number; mode: string; date: string }[];
  recent_evaluations: VisualGDEvaluation[];
}

export function fetchVisualGDPersonas(): Promise<VisualGDPersona[]> {
  return apiRequest<VisualGDPersona[]>('/api/visual-gd/personas');
}

export function createVisualGDRoom(payload: {
  topic_id?: number;
  custom_topic?: string;
  custom_description?: string;
  target_duration_minutes?: number;
  max_participants?: number;
  display_name?: string;
}): Promise<VisualGDRoom> {
  return apiRequest<VisualGDRoom>('/api/visual-gd/rooms', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function joinVisualGDRoom(
  roomCode: string,
  payload: { display_name?: string; is_muted?: boolean; camera_on?: boolean }
): Promise<VisualGDRoom> {
  return apiRequest<VisualGDRoom>(`/api/visual-gd/rooms/${encodeURIComponent(roomCode)}/join`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function heartbeatVisualGDRoom(
  roomCode: string,
  payload: {
    peer_id: string;
    is_muted: boolean;
    camera_on: boolean;
    is_speaking: boolean;
    speaking_delta_seconds: number;
  }
): Promise<VisualGDHeartbeatResponse> {
  return apiRequest<VisualGDHeartbeatResponse>(
    `/api/visual-gd/rooms/${encodeURIComponent(roomCode)}/heartbeat`,
    {
      method: 'POST',
      body: JSON.stringify(payload),
    }
  );
}

export function sendVisualGDSignal(
  roomCode: string,
  payload: {
    from_peer_id: string;
    to_peer_id: string;
    signal_type: string;
    payload: Record<string, unknown>;
  }
): Promise<{ ok: boolean }> {
  return apiRequest<{ ok: boolean }>(`/api/visual-gd/rooms/${encodeURIComponent(roomCode)}/signal`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function postVisualGDTranscript(
  roomCode: string,
  payload: { peer_id: string; content: string; duration_seconds: number }
): Promise<VisualGDTranscript> {
  return apiRequest<VisualGDTranscript>(
    `/api/visual-gd/rooms/${encodeURIComponent(roomCode)}/transcript`,
    {
      method: 'POST',
      body: JSON.stringify(payload),
    }
  );
}

export function startVisualGDRoom(roomCode: string): Promise<VisualGDRoom> {
  return apiRequest<VisualGDRoom>(`/api/visual-gd/rooms/${encodeURIComponent(roomCode)}/start`, {
    method: 'POST',
  });
}

export function endVisualGDRoom(roomCode: string): Promise<VisualGDEvaluation[]> {
  return apiRequest<VisualGDEvaluation[]>(
    `/api/visual-gd/rooms/${encodeURIComponent(roomCode)}/end`,
    { method: 'POST' }
  );
}

export function fetchRoomEvaluations(roomCode: string): Promise<VisualGDEvaluation[]> {
  return apiRequest<VisualGDEvaluation[]>(
    `/api/visual-gd/rooms/${encodeURIComponent(roomCode)}/evaluations`
  );
}

export function leaveVisualGDRoom(roomCode: string, peerId: string): Promise<{ ok: boolean }> {
  return apiRequest<{ ok: boolean }>(
    `/api/visual-gd/rooms/${encodeURIComponent(roomCode)}/leave?peer_id=${encodeURIComponent(peerId)}`,
    { method: 'POST' }
  );
}

export function startVirtualGDSession(payload: {
  topic_id?: number;
  custom_topic?: string;
  custom_description?: string;
  target_duration_minutes?: number;
}): Promise<VisualGDVirtualSession> {
  return apiRequest<VisualGDVirtualSession>('/api/visual-gd/virtual/start', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function fetchVirtualNextTurn(sessionId: number): Promise<VisualGDTurnResponse> {
  return apiRequest<VisualGDTurnResponse>(`/api/visual-gd/virtual/${sessionId}/next-turn`, {
    method: 'POST',
  });
}

export function submitVirtualUserTurn(
  sessionId: number,
  payload: { content: string; duration_seconds: number }
): Promise<VisualGDTurnResponse> {
  return apiRequest<VisualGDTurnResponse>(`/api/visual-gd/virtual/${sessionId}/user-turn`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function endVirtualGDSession(sessionId: number): Promise<VisualGDEvaluation> {
  return apiRequest<VisualGDEvaluation>(`/api/visual-gd/virtual/${sessionId}/end`, {
    method: 'POST',
  });
}

export function fetchVisualGDEvaluations(): Promise<VisualGDEvaluation[]> {
  return apiRequest<VisualGDEvaluation[]>('/api/visual-gd/evaluations');
}

export function fetchVisualGDEvaluation(evalId: number): Promise<VisualGDEvaluation> {
  return apiRequest<VisualGDEvaluation>(`/api/visual-gd/evaluations/${evalId}`);
}

export function fetchVisualGDAnalytics(): Promise<VisualGDAnalytics> {
  return apiRequest<VisualGDAnalytics>('/api/visual-gd/analytics');
}
