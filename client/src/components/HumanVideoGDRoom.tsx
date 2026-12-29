import { useEffect, useRef, useState } from 'react';
import {
  ArrowLeft,
  Camera,
  CameraOff,
  Check,
  Clock,
  Copy,
  LogOut,
  MessageSquare,
  Mic,
  MicOff,
  Play,
  Plus,
  Send,
  Sparkles,
  Square,
  Users,
  Video,
} from 'lucide-react';
import { fetchGDTopics } from '../api/gd';
import type { GDTopic } from '../api/gd';
import {
  createVisualGDRoom,
  endVisualGDRoom,
  fetchRoomEvaluations,
  heartbeatVisualGDRoom,
  joinVisualGDRoom,
  leaveVisualGDRoom,
  postVisualGDTranscript,
  sendVisualGDSignal,
  startVisualGDRoom,
} from '../api/visualGd';
import type {
  VisualGDEvaluation,
  VisualGDParticipant,
  VisualGDRoom,
  VisualGDSignalMessage,
  VisualGDTranscript,
} from '../api/visualGd';
import VisualGDReportView from './VisualGDReportView';

const RTC_CONFIG: RTCConfiguration = {
  iceServers: [
    { urls: 'stun:stun.l.google.com:19302' },
    { urls: 'stun:stun1.l.google.com:19302' },
  ],
};

interface SpeechRecLike {
  continuous: boolean;
  interimResults: boolean;
  lang: string;
  onresult: ((ev: { resultIndex: number; results: ArrayLike<ArrayLike<{ transcript: string }> & { isFinal: boolean }> }) => void) | null;
  onerror: (() => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
}
type SpeechCtor = new () => SpeechRecLike;

function getSpeechCtor(): SpeechCtor | null {
  const w = window as unknown as { SpeechRecognition?: SpeechCtor; webkitSpeechRecognition?: SpeechCtor };
  return w.SpeechRecognition || w.webkitSpeechRecognition || null;
}

function formatTimer(sec: number): string {
  const s = Math.max(0, Math.floor(sec));
  return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
}

function RemoteVideoTile({
  participant,
  stream,
}: {
  participant: VisualGDParticipant;
  stream?: MediaStream;
}) {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  useEffect(() => {
    if (videoRef.current && stream) {
      videoRef.current.srcObject = stream;
    }
  }, [stream]);

  const initials = participant.display_name
    .split(' ')
    .map((p) => p[0])
    .join('')
    .toUpperCase()
    .slice(0, 2);

  return (
    <div
      className={`vgd-video-tile ${participant.is_speaking ? 'speaking' : ''}`}
      style={{ '--vgd-accent': '#6366f1' } as React.CSSProperties}
    >
      {stream && participant.camera_on ? (
        <video ref={videoRef} autoPlay playsInline className="vgd-avatar-img" />
      ) : (
        <div className="vgd-avatar-fallback" style={{ background: '#1e293b' }}>
          {initials}
        </div>
      )}
      <div className="vgd-tile-scrim" />
      <div className="vgd-tile-top-left">
        {participant.is_host && <span className="vgd-pill vgd-pill-mod">Host</span>}
        {participant.is_speaking && <span className="vgd-pill vgd-pill-live">Speaking</span>}
      </div>
      <div className="vgd-tile-top-right">
        {participant.is_muted ? (
          <span className="vgd-mic-dot muted"><MicOff size={12} /></span>
        ) : participant.is_speaking ? (
          <div className="vgd-eq-badge">
            <span style={{ height: 12 }} />
            <span style={{ height: 16 }} />
            <span style={{ height: 9 }} />
          </div>
        ) : (
          <span className="vgd-mic-dot"><Mic size={12} /></span>
        )}
      </div>
      <div className="vgd-tile-bottom">
        <span className="vgd-tile-name">{participant.display_name}</span>
        {participant.speaking_seconds > 0 && (
          <span className="vgd-tile-time">{Math.round(participant.speaking_seconds)}s</span>
        )}
      </div>
    </div>
  );
}

interface HumanVideoGDRoomProps {
  studentId: number;
  studentName: string;
  onBack: () => void;
  onEvaluationSaved: () => void;
}

type Phase = 'lobby' | 'room' | 'results';

export default function HumanVideoGDRoom({
  studentId,
  studentName,
  onBack,
  onEvaluationSaved,
}: HumanVideoGDRoomProps) {
  const [phase, setPhase] = useState<Phase>('lobby');
  const [topics, setTopics] = useState<GDTopic[]>([]);
  const [selectedTopicId, setSelectedTopicId] = useState<number | null>(null);
  const [customTopic, setCustomTopic] = useState('');
  const [durationMin, setDurationMin] = useState(10);
  const [maxParticipants, setMaxParticipants] = useState(8);
  const [joinCode, setJoinCode] = useState('');
  const [displayName, setDisplayName] = useState(studentName);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  // Room state
  const [room, setRoom] = useState<VisualGDRoom | null>(null);
  const [peerId, setPeerId] = useState<string>('');
  const [participants, setParticipants] = useState<VisualGDParticipant[]>([]);
  const [transcripts, setTranscripts] = useState<VisualGDTranscript[]>([]);
  const [remoteStreams, setRemoteStreams] = useState<Record<string, MediaStream>>({});
  const [copiedCode, setCopiedCode] = useState(false);
  const [elapsedSec, setElapsedSec] = useState(0);

  // Local media state
  const [muted, setMuted] = useState(false);
  const [cameraOn, setCameraOn] = useState(true);
  const [isSpeakingLocal, setIsSpeakingLocal] = useState(false);
  const [captionsOn, setCaptionsOn] = useState(false);
  const [manualText, setManualText] = useState('');

  // Results state
  const [evaluations, setEvaluations] = useState<VisualGDEvaluation[]>([]);
  const [selectedEval, setSelectedEval] = useState<VisualGDEvaluation | null>(null);

  const localVideoRef = useRef<HTMLVideoElement | null>(null);
  const localStreamRef = useRef<MediaStream | null>(null);
  const peersRef = useRef<Record<string, RTCPeerConnection>>({});
  const heartbeatRef = useRef<number | null>(null);
  const audioCtxRef = useRef<AudioContext | null>(null);
  const speakingTimerRef = useRef<number | null>(null);
  const speakFlagRef = useRef(false);
  const mutedRef = useRef(false);
  const camRef = useRef(true);
  const recRef = useRef<SpeechRecLike | null>(null);
  const transcriptEndRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    mutedRef.current = muted;
  }, [muted]);
  useEffect(() => {
    camRef.current = cameraOn;
  }, [cameraOn]);
  useEffect(() => {
    speakFlagRef.current = isSpeakingLocal;
  }, [isSpeakingLocal]);

  useEffect(() => {
    fetchGDTopics()
      .then((t) => {
        setTopics(t);
        setSelectedTopicId(t[0]?.id ?? null);
      })
      .catch(() => {});

    return () => {
      cleanupAll();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    transcriptEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [transcripts]);

  useEffect(() => {
    if (phase !== 'room' || room?.status !== 'active') return;
    const id = window.setInterval(() => setElapsedSec((s) => s + 1), 1000);
    return () => window.clearInterval(id);
  }, [phase, room?.status]);

  function cleanupAll() {
    if (heartbeatRef.current) window.clearInterval(heartbeatRef.current);
    if (speakingTimerRef.current) window.clearInterval(speakingTimerRef.current);
    recRef.current?.stop();
    recRef.current = null;
    Object.values(peersRef.current).forEach((pc) => pc.close());
    peersRef.current = {};
    localStreamRef.current?.getTracks().forEach((t) => t.stop());
    localStreamRef.current = null;
    audioCtxRef.current?.close().catch(() => {});
    audioCtxRef.current = null;
  }

  async function initLocalMedia() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: true });
      localStreamRef.current = stream;
      if (localVideoRef.current) localVideoRef.current.srcObject = stream;

      // Real-time local microphone speaking level detection
      const ctx = new AudioContext();
      audioCtxRef.current = ctx;
      const src = ctx.createMediaStreamSource(stream);
      const analyser = ctx.createAnalyser();
      analyser.fftSize = 256;
      src.connect(analyser);
      const data = new Uint8Array(analyser.frequencyBinCount);

      speakingTimerRef.current = window.setInterval(() => {
        if (mutedRef.current) {
          setIsSpeakingLocal(false);
          return;
        }
        analyser.getByteFrequencyData(data);
        const avg = data.reduce((s, v) => s + v, 0) / data.length;
        setIsSpeakingLocal(avg > 22);
      }, 220);
    } catch {
      setError('Camera/microphone access was denied or unavailable. You can still participate via live transcript.');
    }
  }

  useEffect(() => {
    if (phase === 'room' && localStreamRef.current && localVideoRef.current) {
      localVideoRef.current.srcObject = localStreamRef.current;
    }
  }, [phase]);

  function ensurePeerConnection(roomCode: string, myPeerId: string, remotePeerId: string): RTCPeerConnection {
    if (peersRef.current[remotePeerId]) return peersRef.current[remotePeerId];
    const pc = new RTCPeerConnection(RTC_CONFIG);

    if (localStreamRef.current) {
      localStreamRef.current.getTracks().forEach((track) => {
        pc.addTrack(track, localStreamRef.current!);
      });
    }

    pc.onicecandidate = (ev) => {
      if (ev.candidate) {
        void sendVisualGDSignal(roomCode, {
          from_peer_id: myPeerId,
          to_peer_id: remotePeerId,
          signal_type: 'ice-candidate',
          payload: ev.candidate.toJSON() as unknown as Record<string, unknown>,
        });
      }
    };

    pc.ontrack = (ev) => {
      const [stream] = ev.streams;
      if (stream) {
        setRemoteStreams((prev) => ({ ...prev, [remotePeerId]: stream }));
      }
    };

    pc.onconnectionstatechange = () => {
      if (pc.connectionState === 'failed' || pc.connectionState === 'closed') {
        setRemoteStreams((prev) => {
          const next = { ...prev };
          delete next[remotePeerId];
          return next;
        });
      }
    };

    peersRef.current[remotePeerId] = pc;
    return pc;
  }

  async function handleSignal(roomCode: string, myPeerId: string, sig: VisualGDSignalMessage) {
    try {
      if (sig.signal_type === 'peer-joined' && sig.from_peer_id !== myPeerId) {
        const pc = ensurePeerConnection(roomCode, myPeerId, sig.from_peer_id);
        const offer = await pc.createOffer();
        await pc.setLocalDescription(offer);
        await sendVisualGDSignal(roomCode, {
          from_peer_id: myPeerId,
          to_peer_id: sig.from_peer_id,
          signal_type: 'offer',
          payload: offer as unknown as Record<string, unknown>,
        });
      } else if (sig.signal_type === 'offer') {
        const pc = ensurePeerConnection(roomCode, myPeerId, sig.from_peer_id);
        await pc.setRemoteDescription(new RTCSessionDescription(sig.payload as unknown as RTCSessionDescriptionInit));
        const answer = await pc.createAnswer();
        await pc.setLocalDescription(answer);
        await sendVisualGDSignal(roomCode, {
          from_peer_id: myPeerId,
          to_peer_id: sig.from_peer_id,
          signal_type: 'answer',
          payload: answer as unknown as Record<string, unknown>,
        });
      } else if (sig.signal_type === 'answer') {
        const pc = peersRef.current[sig.from_peer_id];
        if (pc && !pc.currentRemoteDescription) {
          await pc.setRemoteDescription(new RTCSessionDescription(sig.payload as unknown as RTCSessionDescriptionInit));
        }
      } else if (sig.signal_type === 'ice-candidate') {
        const pc = peersRef.current[sig.from_peer_id];
        if (pc) {
          await pc.addIceCandidate(new RTCIceCandidate(sig.payload as unknown as RTCIceCandidateInit));
        }
      } else if (sig.signal_type === 'peer-left') {
        peersRef.current[sig.from_peer_id]?.close();
        delete peersRef.current[sig.from_peer_id];
        setRemoteStreams((prev) => {
          const next = { ...prev };
          delete next[sig.from_peer_id];
          return next;
        });
      } else if (sig.signal_type === 'state-changed' && sig.payload?.status === 'ended') {
        const evs = await fetchRoomEvaluations(roomCode);
        setEvaluations(evs);
        const mine = evs.find((e) => e.participant_name === displayName) || evs[0] || null;
        setSelectedEval(mine);
        cleanupAll();
        setPhase('results');
        onEvaluationSaved();
      }
    } catch {
      // ignore transient ICE errors
    }
  }

  function startHeartbeatLoop(roomCode: string, myPeerId: string) {
    if (heartbeatRef.current) window.clearInterval(heartbeatRef.current);
    heartbeatRef.current = window.setInterval(async () => {
      try {
        const res = await heartbeatVisualGDRoom(roomCode, {
          peer_id: myPeerId,
          is_muted: mutedRef.current,
          camera_on: camRef.current,
          is_speaking: speakFlagRef.current,
          speaking_delta_seconds: speakFlagRef.current ? 1.5 : 0.0,
        });
        setRoom(res.room);
        setParticipants(res.room.participants);
        setTranscripts(res.room.transcripts);
        for (const sig of res.signals) {
          await handleSignal(roomCode, myPeerId, sig);
        }
      } catch {
        // retry on next tick
      }
    }, 1500);
  }

  async function enterRoom(created: VisualGDRoom) {
    const myId = created.your_peer_id || '';
    setRoom(created);
    setPeerId(myId);
    setParticipants(created.participants);
    setTranscripts(created.transcripts);
    setElapsedSec(0);
    setPhase('room');
    await initLocalMedia();
    startHeartbeatLoop(created.room_code, myId);
  }

  async function handleCreateRoom() {
    setBusy(true);
    setError('');
    try {
      const created = await createVisualGDRoom({
        topic_id: customTopic.trim() ? undefined : selectedTopicId ?? undefined,
        custom_topic: customTopic.trim() || undefined,
        target_duration_minutes: durationMin,
        max_participants: maxParticipants,
        display_name: displayName.trim() || studentName,
      });
      await enterRoom(created);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not create GD room.');
    } finally {
      setBusy(false);
    }
  }

  async function handleJoinRoom() {
    if (!joinCode.trim()) {
      setError('Enter a 6-character room code to join.');
      return;
    }
    setBusy(true);
    setError('');
    try {
      const joined = await joinVisualGDRoom(joinCode.trim().toUpperCase(), {
        display_name: displayName.trim() || studentName,
        is_muted: muted,
        camera_on: cameraOn,
      });
      await enterRoom(joined);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not join room.');
    } finally {
      setBusy(false);
    }
  }

  function toggleMute() {
    const next = !muted;
    setMuted(next);
    localStreamRef.current?.getAudioTracks().forEach((t) => (t.enabled = !next));
  }

  function toggleCam() {
    const next = !cameraOn;
    setCameraOn(next);
    localStreamRef.current?.getVideoTracks().forEach((t) => (t.enabled = next));
  }

  function toggleLiveCaptions() {
    if (!room || !peerId) return;
    if (captionsOn) {
      recRef.current?.stop();
      recRef.current = null;
      setCaptionsOn(false);
      return;
    }
    const Ctor = getSpeechCtor();
    if (!Ctor) {
      setError('Live speech transcription requires Chrome/Edge. Use the transcript input box instead.');
      return;
    }
    const rec = new Ctor();
    rec.continuous = true;
    rec.interimResults = false;
    rec.lang = 'en-US';
    rec.onresult = (event) => {
      for (let i = event.resultIndex; i < event.results.length; i++) {
        if (event.results[i].isFinal) {
          const text = event.results[i][0].transcript.trim();
          if (text.length >= 2) {
            void postVisualGDTranscript(room.room_code, {
              peer_id: peerId,
              content: text,
              duration_seconds: Math.round(text.split(/\s+/).length / 2.2),
            }).then((t) => setTranscripts((prev) => [...prev, t]));
          }
        }
      }
    };
    rec.onerror = () => setCaptionsOn(false);
    rec.onend = () => setCaptionsOn(false);
    recRef.current = rec;
    rec.start();
    setCaptionsOn(true);
  }

  async function handleSendManualTranscript() {
    if (!room || !peerId || manualText.trim().length < 2) return;
    try {
      const t = await postVisualGDTranscript(room.room_code, {
        peer_id: peerId,
        content: manualText.trim(),
        duration_seconds: Math.round(manualText.trim().split(/\s+/).length / 2.2),
      });
      setTranscripts((prev) => [...prev, t]);
      setManualText('');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to post transcript.');
    }
  }

  async function handleStartGD() {
    if (!room) return;
    try {
      const updated = await startVisualGDRoom(room.room_code);
      setRoom(updated);
      setElapsedSec(0);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not start GD.');
    }
  }

  async function handleEndGD() {
    if (!room || busy) return;
    setBusy(true);
    try {
      const evs = await endVisualGDRoom(room.room_code);
      setEvaluations(evs);
      const mine = evs.find((e) => e.participant_name === displayName) || evs[0] || null;
      setSelectedEval(mine);
      cleanupAll();
      setPhase('results');
      onEvaluationSaved();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not end GD.');
    } finally {
      setBusy(false);
    }
  }

  async function handleLeaveRoom() {
    if (room && peerId) {
      await leaveVisualGDRoom(room.room_code, peerId).catch(() => {});
    }
    cleanupAll();
    setRoom(null);
    setPhase('lobby');
  }

  function copyCode() {
    if (!room) return;
    navigator.clipboard?.writeText(room.room_code).catch(() => {});
    setCopiedCode(true);
    window.setTimeout(() => setCopiedCode(false), 1800);
  }

  // --- RESULTS PHASE ---
  if (phase === 'results' && selectedEval) {
    return (
      <div style={{ display: 'grid', gap: 16 }}>
        {evaluations.length > 1 && (
          <div className="vgd-panel">
            <div className="vgd-label" style={{ marginBottom: 8 }}>
              Individual Participant AI Evaluation Reports ({evaluations.length})
            </div>
            <div className="vgd-chip-group">
              {evaluations.map((ev) => (
                <button
                  key={ev.id}
                  type="button"
                  className={`vgd-select-chip ${selectedEval.id === ev.id ? 'active' : ''}`}
                  onClick={() => setSelectedEval(ev)}
                >
                  {ev.participant_name} ({ev.has_speech_data && ev.overall_score !== null ? `${ev.overall_score}/100` : 'N/A'})
                </button>
              ))}
            </div>
          </div>
        )}
        <VisualGDReportView evaluation={selectedEval} onBack={onBack} backLabel="Back to Visual GD Studio" />
      </div>
    );
  }

  // --- LOBBY PHASE ---
  if (phase === 'lobby') {
    return (
      <div className="vgd-animate" style={{ display: 'grid', gap: 20 }}>
        <div className="vgd-row-between" style={{ flexWrap: 'wrap', gap: 10 }}>
          <button type="button" className="vgd-btn vgd-btn-ghost" onClick={onBack}>
            <ArrowLeft size={16} /> Back to Modes
          </button>
          <span className="vgd-pill vgd-pill-mod">
            <Video size={13} /> Mode 1 • Real Human Video GD (WebRTC)
          </span>
        </div>

        {error && <div className="vgd-alert-warn">{error}</div>}

        <div className="vgd-two-col">
          {/* Create Room */}
          <div className="vgd-panel" style={{ display: 'grid', gap: 14 }}>
            <h3 className="vgd-panel-title">
              <Plus size={18} color="#34d399" /> Create a New GD Room
            </h3>
            <div>
              <label className="vgd-label" htmlFor="host-name">Your Display Name</label>
              <input
                id="host-name"
                className="vgd-input"
                value={displayName}
                onChange={(e) => setDisplayName(e.target.value)}
              />
            </div>

            <div>
              <label className="vgd-label" htmlFor="room-topic">Discussion Topic</label>
              <select
                id="room-topic"
                className="vgd-input"
                value={selectedTopicId ?? ''}
                onChange={(e) => setSelectedTopicId(Number(e.target.value))}
              >
                {topics.map((t) => (
                  <option key={t.id} value={t.id}>{t.topic}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="vgd-label" htmlFor="room-custom">Or Custom Topic (Optional)</label>
              <input
                id="room-custom"
                className="vgd-input"
                placeholder="Enter a custom GD topic..."
                value={customTopic}
                onChange={(e) => setCustomTopic(e.target.value)}
              />
            </div>

            <div className="vgd-two-col" style={{ gap: 10 }}>
              <div>
                <label className="vgd-label">Max Participants</label>
                <div className="vgd-chip-group">
                  {[4, 6, 8].map((n) => (
                    <button
                      key={n}
                      type="button"
                      className={`vgd-select-chip ${maxParticipants === n ? 'active' : ''}`}
                      onClick={() => setMaxParticipants(n)}
                    >
                      {n}
                    </button>
                  ))}
                </div>
              </div>
              <div>
                <label className="vgd-label">Timer</label>
                <div className="vgd-chip-group">
                  {[5, 10, 15].map((m) => (
                    <button
                      key={m}
                      type="button"
                      className={`vgd-select-chip ${durationMin === m ? 'active' : ''}`}
                      onClick={() => setDurationMin(m)}
                    >
                      {m}m
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <button
              type="button"
              className="vgd-btn vgd-btn-primary"
              disabled={busy}
              onClick={handleCreateRoom}
              style={{ padding: '12px 18px' }}
            >
              {busy ? <span className="spinner" /> : <Video size={16} />}
              Create Live Video Room
            </button>
          </div>

          {/* Join by Code */}
          <div className="vgd-panel" style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
            <h3 className="vgd-panel-title">
              <Users size={18} color="#818cf8" /> Join with a Room Code
            </h3>
            <p className="vgd-muted" style={{ fontSize: '0.9rem' }}>
              Share a 6-character code with 4 to 8 peers. Each participant joins with live WebRTC camera &amp; mic video, real-time speaking highlights, and live AI transcript tracking.
            </p>
            <div>
              <label className="vgd-label" htmlFor="join-name">Your Display Name</label>
              <input
                id="join-name"
                className="vgd-input"
                value={displayName}
                onChange={(e) => setDisplayName(e.target.value)}
              />
            </div>
            <div>
              <label className="vgd-label" htmlFor="join-code">6-Character Room Code</label>
              <input
                id="join-code"
                className="vgd-input"
                placeholder="e.g., GD4X8K"
                value={joinCode}
                onChange={(e) => setJoinCode(e.target.value.toUpperCase())}
                style={{ letterSpacing: '0.18em', fontWeight: 700, textTransform: 'uppercase' }}
                maxLength={10}
              />
            </div>
            <button
              type="button"
              className="vgd-btn vgd-btn-success"
              disabled={busy}
              onClick={handleJoinRoom}
              style={{ padding: '12px 18px', marginTop: 'auto' }}
            >
              {busy ? <span className="spinner" /> : <Play size={16} />}
              Join GD Room
            </button>
          </div>
        </div>
      </div>
    );
  }

  // --- ACTIVE ROOM PHASE ---
  const isHost = room?.host_student_id === studentId;
  const otherParticipants = participants.filter((p) => p.peer_id !== peerId);
  const myStats = participants.find((p) => p.peer_id === peerId);
  const totalSlots = 1 + otherParticipants.length;

  return (
    <div className="vgd-meeting-shell vgd-animate">
      {/* Top Bar */}
      <div className="vgd-meeting-topbar">
        <div style={{ minWidth: 0, flex: 1 }}>
          <div className="vgd-chip-group" style={{ marginBottom: 4 }}>
            <span className={`vgd-pill ${room?.status === 'active' ? 'vgd-pill-live' : 'vgd-pill-mod'}`}>
              {room?.status === 'active' ? '● GD IN PROGRESS' : 'WAITING LOBBY'}
            </span>
            <button type="button" className="vgd-code-pill" onClick={copyCode} title="Copy room code">
              {copiedCode ? <Check size={12} /> : <Copy size={12} />}
              Code: {room?.room_code}
            </button>
          </div>
          <div className="vgd-meeting-topic">{room?.topic_title}</div>
        </div>

        <div className="vgd-chip-group">
          <span className="vgd-timer">
            <Clock size={14} /> {formatTimer(elapsedSec)}
          </span>
          <span className="vgd-pill">
            <Users size={13} /> {participants.length}/{room?.max_participants || 8}
          </span>
          <span className="vgd-pill">
            <Sparkles size={12} color="#34d399" /> AI {room?.status === 'active' ? 'Analyzing' : 'Ready'}
          </span>
        </div>
      </div>

      {error && <div className="vgd-alert-warn" style={{ marginBottom: 12 }}>{error}</div>}

      <div className="vgd-meeting-body">
        <div className={`vgd-grid-dynamic cols-${totalSlots <= 1 ? 1 : totalSlots <= 4 ? 2 : totalSlots <= 6 ? 3 : 4}`}>
          {/* Local User Video Tile */}
          <div
            className={`vgd-video-tile ${isSpeakingLocal && !muted ? 'speaking' : ''}`}
            style={{ '--vgd-accent': '#10b981' } as React.CSSProperties}
          >
            {cameraOn ? (
              <video
                ref={localVideoRef}
                autoPlay
                playsInline
                muted
                className="vgd-avatar-img"
                style={{ transform: 'scaleX(-1)' }}
              />
            ) : (
              <div className="vgd-avatar-fallback" style={{ background: '#1e293b' }}>
                {displayName
                  .split(' ')
                  .map((p) => p[0])
                  .join('')
                  .toUpperCase()
                  .slice(0, 2)}
              </div>
            )}
            <div className="vgd-tile-scrim" />
            <div className="vgd-tile-top-left">
              <span className="vgd-pill" style={{ background: 'rgba(16,185,129,0.22)', color: '#a7f3d0' }}>
                You {isHost ? '• Host' : ''}
              </span>
              {isSpeakingLocal && !muted && <span className="vgd-pill vgd-pill-live">Speaking</span>}
            </div>
            <div className="vgd-tile-top-right">
              {muted ? (
                <span className="vgd-mic-dot muted"><MicOff size={12} /></span>
              ) : isSpeakingLocal ? (
                <div className="vgd-eq-badge">
                  <span style={{ height: 11 }} />
                  <span style={{ height: 17 }} />
                  <span style={{ height: 10 }} />
                </div>
              ) : (
                <span className="vgd-mic-dot"><Mic size={12} /></span>
              )}
            </div>
            <div className="vgd-tile-bottom">
              <span className="vgd-tile-name">{displayName}</span>
              {myStats && myStats.speaking_seconds > 0 && (
                <span className="vgd-tile-time">{Math.round(myStats.speaking_seconds)}s</span>
              )}
            </div>
          </div>

          {otherParticipants.map((p) => (
            <RemoteVideoTile key={p.peer_id} participant={p} stream={remoteStreams[p.peer_id]} />
          ))}
        </div>

        {/* Live Transcript Side Panel */}
        <aside className="vgd-side-panel">
          <div className="vgd-side-head">
            <MessageSquare size={15} color="#818cf8" />
            <span>Live Transcript ({transcripts.length})</span>
          </div>

          <div className="vgd-transcript-scroll">
            {transcripts.length === 0 ? (
              <div className="vgd-empty-box" style={{ padding: 20, fontSize: '0.84rem' }}>
                Enable <strong>Live Captions</strong> below or submit your spoken contribution to feed the AI Evaluation Engine.
              </div>
            ) : (
              transcripts.map((t) => (
                <div key={t.id} className={`vgd-msg ${t.speaker_id === peerId ? 'user' : ''}`}>
                  <div className="vgd-msg-meta">
                    <strong>{t.speaker_name}</strong>
                    <span className="vgd-rel-tag">{Math.round(t.relevance_score)}% rel</span>
                  </div>
                  <p>{t.content}</p>
                </div>
              ))
            )}
            <div ref={transcriptEndRef} />
          </div>

          <div className="vgd-composer">
            <textarea
              className="vgd-textarea"
              placeholder="Log a spoken point manually if needed..."
              value={manualText}
              onChange={(e) => setManualText(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  void handleSendManualTranscript();
                }
              }}
            />
            <button
              type="button"
              className="vgd-btn vgd-btn-primary"
              style={{ width: '100%', padding: '9px 14px' }}
              onClick={handleSendManualTranscript}
            >
              <Send size={14} /> Add to Transcript
            </button>
          </div>
        </aside>
      </div>

      {/* Bottom Meeting Controls */}
      <div className="vgd-control-bar">
        <button type="button" className={`vgd-ctrl-btn ${muted ? 'off' : ''}`} onClick={toggleMute}>
          {muted ? <MicOff size={19} /> : <Mic size={19} />}
          <span>{muted ? 'Unmute' : 'Mute'}</span>
        </button>

        <button type="button" className={`vgd-ctrl-btn ${!cameraOn ? 'off' : ''}`} onClick={toggleCam}>
          {cameraOn ? <Camera size={19} /> : <CameraOff size={19} />}
          <span>{cameraOn ? 'Cam On' : 'Cam Off'}</span>
        </button>

        <button
          type="button"
          className={`vgd-ctrl-btn ${captionsOn ? 'active-green' : ''}`}
          onClick={toggleLiveCaptions}
        >
          <Sparkles size={18} />
          <span>{captionsOn ? 'Captions On' : 'Live Captions'}</span>
        </button>

        {isHost && room?.status === 'waiting' && (
          <button type="button" className="vgd-ctrl-btn active-green" onClick={handleStartGD}>
            <Play size={18} />
            <span>Start GD</span>
          </button>
        )}

        {isHost && (
          <button type="button" className="vgd-ctrl-btn danger" disabled={busy} onClick={handleEndGD}>
            <Square size={17} />
            <span>End GD</span>
          </button>
        )}

        <button type="button" className="vgd-ctrl-btn" onClick={handleLeaveRoom}>
          <LogOut size={18} />
          <span>Leave Room</span>
        </button>
      </div>
    </div>
  );
}
