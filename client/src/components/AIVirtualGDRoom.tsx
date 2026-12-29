import { useEffect, useRef, useState } from 'react';
import {
  ArrowLeft,
  Bot,
  Camera,
  CameraOff,
  CheckCircle2,
  Clock,
  Hand,
  MessageSquare,
  Mic,
  MicOff,
  Pause,
  Play,
  Send,
  Sparkles,
  Square,
  Users,
  Volume2,
  VolumeX,
} from 'lucide-react';
import { fetchGDTopics } from '../api/gd';
import type { GDTopic } from '../api/gd';
import {
  endVirtualGDSession,
  fetchVisualGDPersonas,
  fetchVirtualNextTurn,
  startVirtualGDSession,
  submitVirtualUserTurn,
} from '../api/visualGd';
import type {
  VisualGDEvaluation,
  VisualGDPersona,
  VisualGDTranscript,
  VisualGDVirtualSession,
} from '../api/visualGd';
import VisualAvatarTile from './VisualAvatarTile';
import VisualGDReportView from './VisualGDReportView';

interface SpeechRecognitionEventLike {
  resultIndex: number;
  results: ArrayLike<ArrayLike<{ transcript: string }> & { isFinal: boolean }>;
}

interface SpeechRecognitionLike {
  continuous: boolean;
  interimResults: boolean;
  lang: string;
  onresult: ((ev: SpeechRecognitionEventLike) => void) | null;
  onerror: (() => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
}

type SpeechCtor = new () => SpeechRecognitionLike;

function getSpeechCtor(): SpeechCtor | null {
  const w = window as unknown as {
    SpeechRecognition?: SpeechCtor;
    webkitSpeechRecognition?: SpeechCtor;
  };
  return w.SpeechRecognition || w.webkitSpeechRecognition || null;
}

function selectVoiceForPersona(persona: VisualGDPersona, voices: SpeechSynthesisVoice[]): SpeechSynthesisVoice | null {
  if (!voices.length) return null;
  const english = voices.filter((v) => v.lang.toLowerCase().startsWith('en'));
  const pool = english.length ? english : voices;
  const femaleHints = ['female', 'zira', 'samantha', 'victoria', 'karen', 'moira', 'veena', 'heera', 'aria', 'jenny', 'neerja', 'google uk english female'];
  const maleHints = ['male', 'david', 'daniel', 'mark', 'rishi', 'prabhat', 'guy', 'alex', 'fred', 'george', 'google uk english male'];
  const hints = persona.voice_gender === 'female' ? femaleHints : maleHints;

  const matched = pool.filter((v) => hints.some((h) => v.name.toLowerCase().includes(h)));
  const candidates = matched.length ? matched : pool;
  // Deterministic offset so two same-gender personas pick distinct voices when available
  const hash = persona.id.split('').reduce((a, c) => a + c.charCodeAt(0), 0);
  return candidates[hash % candidates.length] || pool[0];
}

function formatTimer(sec: number): string {
  const s = Math.max(0, Math.floor(sec));
  return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
}

interface AIVirtualGDRoomProps {
  studentName: string;
  onBack: () => void;
  onEvaluationSaved: () => void;
}

type Phase = 'setup' | 'live' | 'report';

export default function AIVirtualGDRoom({
  studentName,
  onBack,
  onEvaluationSaved,
}: AIVirtualGDRoomProps) {
  const [phase, setPhase] = useState<Phase>('setup');
  const [topics, setTopics] = useState<GDTopic[]>([]);
  const [personas, setPersonas] = useState<VisualGDPersona[]>([]);
  const [selectedTopicId, setSelectedTopicId] = useState<number | null>(null);
  const [customTopic, setCustomTopic] = useState('');
  const [durationMinutes, setDurationMinutes] = useState(8);
  const [loadingSetup, setLoadingSetup] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  // Live session state
  const [session, setSession] = useState<VisualGDVirtualSession | null>(null);
  const [transcripts, setTranscripts] = useState<VisualGDTranscript[]>([]);
  const [activeSpeakerId, setActiveSpeakerId] = useState<string | null>(null);
  const [activeIntent, setActiveIntent] = useState<string>('');
  const [speechLevel, setSpeechLevel] = useState(0);
  const [speakerSeconds, setSpeakerSeconds] = useState<Record<string, number>>({});
  const [currentPhaseLabel, setCurrentPhaseLabel] = useState('opening');
  const [discussionProgress, setDiscussionProgress] = useState(7);
  const [promptedUser, setPromptedUser] = useState(false);
  const [aiPaused, setAiPaused] = useState(false);
  const [ttsEnabled, setTtsEnabled] = useState(true);
  const [elapsedSec, setElapsedSec] = useState(0);
  const [handRaised, setHandRaised] = useState(false);
  const [isAiThinking, setIsAiThinking] = useState(false);

  // User media & speech capture
  const [cameraOn, setCameraOn] = useState(true);
  const [micActive, setMicActive] = useState(false);
  const [draftInput, setDraftInput] = useState('');
  const [interimText, setInterimText] = useState('');
  const [userSpeakStart, setUserSpeakStart] = useState<number | null>(null);
  const [userSpeakingSec, setUserSpeakingSec] = useState(0);
  const [userTurns, setUserTurns] = useState(0);

  // Report state
  const [evaluation, setEvaluation] = useState<VisualGDEvaluation | null>(null);

  const userVideoRef = useRef<HTMLVideoElement | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const recognitionRef = useRef<SpeechRecognitionLike | null>(null);
  const voicesRef = useRef<SpeechSynthesisVoice[]>([]);
  const autoLoopTimerRef = useRef<number | null>(null);
  const transcriptEndRef = useRef<HTMLDivElement | null>(null);
  const mountedRef = useRef(true);
  const aiPausedRef = useRef(false);
  const handRaisedRef = useRef(false);
  const micActiveRef = useRef(false);
  const ttsEnabledRef = useRef(true);

  useEffect(() => {
    aiPausedRef.current = aiPaused;
  }, [aiPaused]);
  useEffect(() => {
    handRaisedRef.current = handRaised;
  }, [handRaised]);
  useEffect(() => {
    micActiveRef.current = micActive;
  }, [micActive]);
  useEffect(() => {
    ttsEnabledRef.current = ttsEnabled;
  }, [ttsEnabled]);

  // Load topics, personas, and speech synthesis voices
  useEffect(() => {
    mountedRef.current = true;
    const loadVoices = () => {
      if ('speechSynthesis' in window) {
        voicesRef.current = window.speechSynthesis.getVoices();
      }
    };
    loadVoices();
    if ('speechSynthesis' in window) {
      window.speechSynthesis.onvoiceschanged = loadVoices;
    }

    Promise.all([fetchGDTopics(), fetchVisualGDPersonas()])
      .then(([t, p]) => {
        if (!mountedRef.current) return;
        setTopics(t);
        setSelectedTopicId(t[0]?.id ?? null);
        setPersonas(p);
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load Virtual GD setup.'))
      .finally(() => mountedRef.current && setLoadingSetup(false));

    return () => {
      mountedRef.current = false;
      cleanupLiveResources();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Scroll transcript to bottom on new turn
  useEffect(() => {
    transcriptEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [transcripts, interimText]);

  // Session timer
  useEffect(() => {
    if (phase !== 'live') return;
    const id = window.setInterval(() => setElapsedSec((s) => s + 1), 1000);
    return () => window.clearInterval(id);
  }, [phase]);

  function cleanupLiveResources() {
    if (autoLoopTimerRef.current) {
      window.clearTimeout(autoLoopTimerRef.current);
      autoLoopTimerRef.current = null;
    }
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    recognitionRef.current?.stop();
    recognitionRef.current = null;
    streamRef.current?.getTracks().forEach((tr) => tr.stop());
    streamRef.current = null;
  }

  async function initCamera(enable: boolean) {
    if (!enable) {
      streamRef.current?.getVideoTracks().forEach((t) => (t.enabled = false));
      setCameraOn(false);
      return;
    }
    if (streamRef.current) {
      const vt = streamRef.current.getVideoTracks()[0];
      if (vt) {
        vt.enabled = true;
        setCameraOn(true);
        if (userVideoRef.current) userVideoRef.current.srcObject = streamRef.current;
        return;
      }
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
      streamRef.current = stream;
      setCameraOn(true);
      if (userVideoRef.current) {
        userVideoRef.current.srcObject = stream;
      }
    } catch {
      setCameraOn(false);
    }
  }

  // Attach webcam stream whenever video element mounts in live phase
  useEffect(() => {
    if (phase === 'live' && streamRef.current && userVideoRef.current) {
      userVideoRef.current.srcObject = streamRef.current;
    }
  }, [phase]);

  function speakPersonaUtterance(persona: VisualGDPersona, text: string, intent: string): Promise<void> {
    return new Promise((resolve) => {
      if (!mountedRef.current) return resolve();
      setActiveSpeakerId(persona.id);
      setActiveIntent(intent);

      // Animate realistic syllable-energy envelope for lip sync
      let energyTimer = window.setInterval(() => {
        setSpeechLevel(0.25 + Math.random() * 0.72);
      }, 115);

      const finish = () => {
        window.clearInterval(energyTimer);
        setSpeechLevel(0);
        setActiveSpeakerId((prev) => (prev === persona.id ? null : prev));
        setActiveIntent('');
        resolve();
      };

      if (!ttsEnabledRef.current || !('speechSynthesis' in window)) {
        const words = text.split(/\s+/).length;
        const ms = Math.min(7500, Math.max(2400, words * 210));
        window.setTimeout(finish, ms);
        return;
      }

      try {
        window.speechSynthesis.cancel();
        const utter = new SpeechSynthesisUtterance(text);
        const voice = selectVoiceForPersona(persona, voicesRef.current);
        if (voice) utter.voice = voice;
        utter.pitch = persona.voice_pitch;
        utter.rate = persona.voice_rate;
        utter.volume = 1.0;

        utter.onboundary = () => {
          setSpeechLevel(0.75 + Math.random() * 0.25);
        };
        utter.onend = finish;
        utter.onerror = finish;
        window.speechSynthesis.speak(utter);

        // Safety cap in case browser stalls onend
        const safetyMs = Math.min(20000, Math.max(5500, text.split(/\s+/).length * 460));
        window.setTimeout(() => {
          if (window.speechSynthesis.speaking) return;
          finish();
        }, safetyMs);
      } catch {
        finish();
      }
    });
  }

  function scheduleNextAiTurn(sessionId: number, delayMs = 2600) {
    if (autoLoopTimerRef.current) {
      window.clearTimeout(autoLoopTimerRef.current);
    }
    autoLoopTimerRef.current = window.setTimeout(async () => {
      if (!mountedRef.current || aiPausedRef.current || handRaisedRef.current || micActiveRef.current) {
        return;
      }
      await runNextAiTurn(sessionId);
    }, delayMs);
  }

  async function runNextAiTurn(sessionId: number) {
    if (!mountedRef.current || isAiThinking) return;
    setIsAiThinking(true);
    try {
      const res = await fetchVirtualNextTurn(sessionId);
      if (!mountedRef.current) return;
      if (res.ai_transcript) {
        const aiT = res.ai_transcript;
        setTranscripts((prev) => [...prev, aiT]);
        setSpeakerSeconds((prev) => ({
          ...prev,
          [aiT.speaker_id]: (prev[aiT.speaker_id] || 0) + aiT.duration_seconds,
        }));
        setCurrentPhaseLabel(res.current_phase);
        setDiscussionProgress(res.discussion_progress);
        setPromptedUser(res.prompt_user);

        const persona = personas.find((p) => p.id === aiT.speaker_id);
        setIsAiThinking(false);
        if (persona) {
          await speakPersonaUtterance(persona, aiT.content, aiT.intent_tag);
        }
        // If AI prompted the user, pause gently so the user can speak
        if (res.prompt_user) {
          scheduleNextAiTurn(sessionId, 11000);
        } else if (!aiPausedRef.current && !handRaisedRef.current && !micActiveRef.current) {
          scheduleNextAiTurn(sessionId, 2800);
        }
      } else {
        setIsAiThinking(false);
      }
    } catch {
      setIsAiThinking(false);
    }
  }

  async function handleStartSession() {
    setBusy(true);
    setError('');
    try {
      const started = await startVirtualGDSession({
        topic_id: customTopic.trim() ? undefined : selectedTopicId ?? undefined,
        custom_topic: customTopic.trim() || undefined,
        target_duration_minutes: durationMinutes,
      });
      setSession(started);
      setPersonas(started.personas);
      setTranscripts(started.transcripts);
      setCurrentPhaseLabel(started.current_phase);
      setDiscussionProgress(7);
      setElapsedSec(0);
      setUserSpeakingSec(0);
      setUserTurns(0);
      setSpeakerSeconds({});
      setPromptedUser(false);
      setAiPaused(false);
      setHandRaised(false);
      setPhase('live');

      await initCamera(true);

      // Speak Moderator's intro, then begin AI panelist turn-taking
      const introT = started.transcripts[0];
      if (introT) {
        setSpeakerSeconds({ [introT.speaker_id]: introT.duration_seconds });
        const mod = started.personas.find((p) => p.id === introT.speaker_id);
        if (mod) {
          await speakPersonaUtterance(mod, introT.content, introT.intent_tag);
        }
      }
      if (!aiPausedRef.current) {
        scheduleNextAiTurn(started.id, 1800);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to start AI Virtual GD.');
    } finally {
      setBusy(false);
    }
  }

  function toggleUserMic() {
    if (micActive) {
      recognitionRef.current?.stop();
      setMicActive(false);
      setInterimText('');
      return;
    }
    const Ctor = getSpeechCtor();
    if (!Ctor) {
      setError('Live speech recognition requires Chrome/Edge. You can still type your response below.');
      return;
    }
    if (autoLoopTimerRef.current) {
      window.clearTimeout(autoLoopTimerRef.current);
      autoLoopTimerRef.current = null;
    }
    if ('speechSynthesis' in window) window.speechSynthesis.cancel();
    setActiveSpeakerId(null);
    setError('');
    setHandRaised(false);
    setPromptedUser(false);
    setUserSpeakStart(Date.now());

    const rec = new Ctor();
    rec.continuous = true;
    rec.interimResults = true;
    rec.lang = 'en-US';
    rec.onresult = (event) => {
      let finals = '';
      let interim = '';
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const piece = event.results[i][0].transcript;
        if (event.results[i].isFinal) finals += piece + ' ';
        else interim += piece;
      }
      if (finals.trim()) {
        setDraftInput((prev) => (prev ? `${prev.trim()} ${finals.trim()}` : finals.trim()));
      }
      setInterimText(interim.trim());
    };
    rec.onerror = () => {
      setMicActive(false);
      setInterimText('');
    };
    rec.onend = () => {
      setMicActive(false);
      setInterimText('');
    };
    recognitionRef.current = rec;
    rec.start();
    setMicActive(true);
  }

  async function handleSendUserTurn() {
    if (!session || busy) return;
    const content = (draftInput + (interimText ? ' ' + interimText : '')).trim();
    if (content.length < 3) {
      setError('Speak or type at least a short sentence before sending your contribution.');
      return;
    }

    recognitionRef.current?.stop();
    setMicActive(false);
    setInterimText('');
    if (autoLoopTimerRef.current) {
      window.clearTimeout(autoLoopTimerRef.current);
      autoLoopTimerRef.current = null;
    }
    if ('speechSynthesis' in window) window.speechSynthesis.cancel();

    const durationSec = userSpeakStart
      ? Math.max(2, Math.round((Date.now() - userSpeakStart) / 1000))
      : Math.round(content.split(/\s+/).length / 2.2);

    setBusy(true);
    setError('');
    setDraftInput('');
    setHandRaised(false);
    setPromptedUser(false);
    setUserSpeakStart(null);

    try {
      const res = await submitVirtualUserTurn(session.id, {
        content,
        duration_seconds: durationSec,
      });
      if (res.user_transcript) {
        setTranscripts((prev) => [...prev, res.user_transcript!]);
      }
      setUserSpeakingSec(res.speaking_seconds);
      setUserTurns(res.user_turns);
      setCurrentPhaseLabel(res.current_phase);
      setDiscussionProgress(res.discussion_progress);

      if (res.ai_transcript) {
        const aiT = res.ai_transcript;
        setTranscripts((prev) => [...prev, aiT]);
        setSpeakerSeconds((prev) => ({
          ...prev,
          [aiT.speaker_id]: (prev[aiT.speaker_id] || 0) + aiT.duration_seconds,
        }));
        setPromptedUser(res.prompt_user);
        setBusy(false);

        const persona = personas.find((p) => p.id === aiT.speaker_id);
        if (persona) {
          await speakPersonaUtterance(persona, aiT.content, aiT.intent_tag);
        }
        if (res.prompt_user) {
          scheduleNextAiTurn(session.id, 11500);
        } else if (!aiPausedRef.current) {
          scheduleNextAiTurn(session.id, 3000);
        }
      } else {
        setBusy(false);
      }
    } catch (err) {
      setBusy(false);
      setError(err instanceof Error ? err.message : 'Failed to process your response.');
    }
  }

  async function handleEndSession() {
    if (!session || busy) return;
    cleanupLiveResources();
    setBusy(true);
    setError('');
    try {
      const report = await endVirtualGDSession(session.id);
      setEvaluation(report);
      setPhase('report');
      onEvaluationSaved();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not generate evaluation report.');
    } finally {
      setBusy(false);
    }
  }

  // --- REPORT PHASE ---
  if (phase === 'report' && evaluation) {
    return (
      <VisualGDReportView
        evaluation={evaluation}
        onBack={onBack}
        backLabel="Back to Visual GD Studio"
      />
    );
  }

  // --- SETUP PHASE ---
  if (phase === 'setup') {
    return (
      <div className="vgd-animate" style={{ display: 'grid', gap: 20 }}>
        <div className="vgd-row-between" style={{ flexWrap: 'wrap', gap: 10 }}>
          <button type="button" className="vgd-btn vgd-btn-ghost" onClick={onBack}>
            <ArrowLeft size={16} /> Back to Modes
          </button>
          <span className="vgd-pill vgd-pill-mod">
            <Bot size={13} /> Mode 2 • Realistic AI Virtual GD
          </span>
        </div>

        {error && <div className="vgd-alert-warn">{error}</div>}

        {loadingSetup ? (
          <div className="vgd-panel vgd-empty-box">Loading realistic AI panel and topics...</div>
        ) : (
          <>
            {/* Meet the 5 AI Participants */}
            <div className="vgd-panel">
              <div className="vgd-row-between" style={{ marginBottom: 14, flexWrap: 'wrap' }}>
                <div>
                  <h3 className="vgd-panel-title" style={{ margin: 0 }}>
                    <Users size={17} color="#818cf8" /> Meet Your AI Panel (5 Realistic Participants)
                  </h3>
                  <p className="vgd-muted" style={{ marginTop: 3 }}>
                    Each participant has a unique human portrait, speaking voice, personality, and turn-taking memory.
                  </p>
                </div>
              </div>
              <div className="vgd-persona-strip">
                {personas.map((p) => (
                  <div key={p.id} className="vgd-persona-card">
                    <VisualAvatarTile persona={p} isSpeaking={false} compact />
                    <div style={{ padding: '10px 10px 12px' }}>
                      <div style={{ fontSize: '0.78rem', color: '#cbd5e1', lineHeight: 1.4 }}>
                        {p.personality}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Topic & Config */}
            <div className="vgd-two-col">
              <div className="vgd-panel">
                <h3 className="vgd-panel-title">Choose Discussion Topic</h3>
                <div className="vgd-topic-list">
                  {topics.map((t) => (
                    <button
                      key={t.id}
                      type="button"
                      className={`vgd-topic-opt ${!customTopic.trim() && selectedTopicId === t.id ? 'active' : ''}`}
                      onClick={() => {
                        setSelectedTopicId(t.id);
                        setCustomTopic('');
                      }}
                    >
                      <div className="vgd-row-between" style={{ marginBottom: 4 }}>
                        <span className="vgd-pill">{t.category}</span>
                        <span className="vgd-muted" style={{ fontSize: '0.74rem' }}>{t.difficulty_level}</span>
                      </div>
                      <div style={{ fontWeight: 700, fontSize: '0.92rem', color: '#f8fafc' }}>{t.topic}</div>
                    </button>
                  ))}
                </div>
              </div>

              <div className="vgd-panel" style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
                <h3 className="vgd-panel-title">Session Settings</h3>
                <div>
                  <label className="vgd-label" htmlFor="vgd-custom-topic">Or Enter a Custom Topic (Optional)</label>
                  <input
                    id="vgd-custom-topic"
                    type="text"
                    className="vgd-input"
                    placeholder="e.g., Should AI coding interviews replace DSA rounds?"
                    value={customTopic}
                    onChange={(e) => setCustomTopic(e.target.value)}
                  />
                </div>

                <div>
                  <label className="vgd-label">Target Duration</label>
                  <div className="vgd-chip-group">
                    {[5, 8, 12, 15].map((m) => (
                      <button
                        key={m}
                        type="button"
                        className={`vgd-select-chip ${durationMinutes === m ? 'active' : ''}`}
                        onClick={() => setDurationMinutes(m)}
                      >
                        {m} min
                      </button>
                    ))}
                  </div>
                </div>

                <div className="vgd-info-box">
                  <Sparkles size={15} style={{ flexShrink: 0, marginTop: 2, color: '#818cf8' }} />
                  <span>
                    <strong>How it works:</strong> Dr. Meera opens the GD, AI panelists debate with distinct voices and contextual memory, and you jump in via microphone (or text). After ending, receive a transparent 100-mark rubric report.
                  </span>
                </div>

                <button
                  type="button"
                  className="vgd-btn vgd-btn-primary"
                  disabled={busy}
                  onClick={handleStartSession}
                  style={{ marginTop: 'auto', padding: '13px 20px', fontSize: '0.98rem' }}
                >
                  {busy ? <span className="spinner" /> : <Play size={16} />}
                  Enter Virtual GD Meeting
                </button>
              </div>
            </div>
          </>
        )}
      </div>
    );
  }

  // --- LIVE MEETING PHASE ---
  const avgRel =
    transcripts.filter((t) => t.speaker_role === 'user').length > 0
      ? Math.round(
          transcripts
            .filter((t) => t.speaker_role === 'user')
            .reduce((s, t) => s + t.relevance_score, 0) /
            transcripts.filter((t) => t.speaker_role === 'user').length
        )
      : null;

  return (
    <div className="vgd-meeting-shell vgd-animate">
      {/* Top Meeting Header */}
      <div className="vgd-meeting-topbar">
        <div style={{ minWidth: 0, flex: 1 }}>
          <div className="vgd-chip-group" style={{ marginBottom: 4 }}>
            <span className="vgd-pill vgd-pill-live">● LIVE AI GD</span>
            <span className="vgd-pill" style={{ textTransform: 'capitalize' }}>
              Phase: {currentPhaseLabel}
            </span>
          </div>
          <div className="vgd-meeting-topic">{session?.topic_title}</div>
        </div>

        <div className="vgd-chip-group">
          <span className="vgd-timer">
            <Clock size={14} /> {formatTimer(elapsedSec)}
          </span>
          <span className="vgd-pill">
            <Users size={13} /> 6 Participants
          </span>
        </div>
      </div>

      {/* Progress Strip */}
      <div className="vgd-progress-strip">
        <div className="vgd-row-between" style={{ fontSize: '0.76rem', color: '#94a3b8' }}>
          <span>Discussion Progress</span>
          <span>
            Your Turns: <strong style={{ color: '#e2e8f0' }}>{userTurns}</strong> • Speaking:{' '}
            <strong style={{ color: '#e2e8f0' }}>{Math.round(userSpeakingSec)}s</strong>
            {avgRel !== null && (
              <>
                {' '}• Relevance: <strong style={{ color: '#34d399' }}>{avgRel}%</strong>
              </>
            )}
          </span>
        </div>
        <div className="vgd-bar-track" style={{ height: 5, marginTop: 5 }}>
          <div
            className="vgd-bar-fill"
            style={{ width: `${discussionProgress}%`, background: 'linear-gradient(90deg, #6366f1, #34d399)' }}
          />
        </div>
      </div>

      {error && <div className="vgd-alert-warn" style={{ marginBottom: 12 }}>{error}</div>}
      {promptedUser && !micActive && (
        <div className="vgd-prompt-banner">
          <Sparkles size={15} />
          <span>The panel just invited your perspective! Click <strong>Speak</strong> or type your response below.</span>
        </div>
      )}

      {/* Main Meeting Area: 6-Tile Video Grid + Side Transcript Panel */}
      <div className="vgd-meeting-body">
        <div className="vgd-grid-6">
          {personas.map((persona) => (
            <VisualAvatarTile
              key={persona.id}
              persona={persona}
              isSpeaking={activeSpeakerId === persona.id}
              speechLevel={activeSpeakerId === persona.id ? speechLevel : 0}
              speakingSeconds={speakerSeconds[persona.id] || 0}
              lastIntent={activeSpeakerId === persona.id ? activeIntent : undefined}
            />
          ))}

          {/* Real User's Live Webcam Tile */}
          <div
            className={`vgd-video-tile ${micActive ? 'speaking' : ''}`}
            style={{ '--vgd-accent': '#10b981' } as React.CSSProperties}
          >
            {cameraOn ? (
              <video
                ref={userVideoRef}
                autoPlay
                playsInline
                muted
                className="vgd-avatar-img"
                style={{ transform: 'scaleX(-1)' }}
              />
            ) : (
              <div className="vgd-avatar-fallback" style={{ background: '#1e293b' }}>
                {studentName
                  .split(' ')
                  .map((p) => p[0])
                  .join('')
                  .toUpperCase()
                  .slice(0, 2)}
              </div>
            )}
            <div className="vgd-tile-scrim" />
            <div className="vgd-tile-top-left">
              <span className="vgd-pill" style={{ background: 'rgba(16,185,129,0.22)', borderColor: 'rgba(16,185,129,0.45)', color: '#a7f3d0' }}>
                You
              </span>
              {handRaised && <span className="vgd-pill vgd-pill-mod"><Hand size={11} /> Raised</span>}
            </div>
            <div className="vgd-tile-top-right">
              {micActive ? (
                <div className="vgd-eq-badge">
                  <span style={{ height: 12 }} />
                  <span style={{ height: 16 }} />
                  <span style={{ height: 10 }} />
                </div>
              ) : (
                <span className="vgd-mic-dot muted">
                  <MicOff size={12} />
                </span>
              )}
            </div>
            <div className="vgd-tile-bottom">
              <span className="vgd-tile-name">{studentName}</span>
              {userSpeakingSec > 0 && (
                <span className="vgd-tile-time">{Math.round(userSpeakingSec)}s</span>
              )}
            </div>
          </div>
        </div>

        {/* Side Panel: Live Transcript & Quick Input */}
        <aside className="vgd-side-panel">
          <div className="vgd-side-head">
            <MessageSquare size={15} color="#818cf8" />
            <span>Live Transcript</span>
            {isAiThinking && <span className="vgd-thinking-dot">AI thinking...</span>}
          </div>

          <div className="vgd-transcript-scroll">
            {transcripts.map((t) => (
              <div
                key={t.id}
                className={`vgd-msg ${t.speaker_role === 'user' ? 'user' : t.speaker_role === 'moderator' ? 'mod' : ''}`}
              >
                <div className="vgd-msg-meta">
                  <strong>{t.speaker_name}</strong>
                  <span className="vgd-rel-tag">{Math.round(t.relevance_score)}% rel</span>
                </div>
                <p>{t.content}</p>
              </div>
            ))}
            {interimText && (
              <div className="vgd-msg user" style={{ opacity: 0.78 }}>
                <div className="vgd-msg-meta"><strong>{studentName} (listening...)</strong></div>
                <p>{interimText}</p>
              </div>
            )}
            <div ref={transcriptEndRef} />
          </div>

          <div className="vgd-composer">
            <textarea
              className="vgd-textarea"
              placeholder={micActive ? 'Listening to your voice... click Send when done.' : 'Speak with the mic or type your argument...'}
              value={draftInput}
              onChange={(e) => setDraftInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  void handleSendUserTurn();
                }
              }}
            />
            <button
              type="button"
              className="vgd-btn vgd-btn-primary"
              style={{ width: '100%', padding: '9px 14px' }}
              disabled={busy}
              onClick={handleSendUserTurn}
            >
              {busy ? <span className="spinner" /> : <Send size={14} />}
              Submit Contribution
            </button>
          </div>
        </aside>
      </div>

      {/* Google Meet Style Bottom Control Bar */}
      <div className="vgd-control-bar">
        <button
          type="button"
          className={`vgd-ctrl-btn ${micActive ? 'active-green' : ''}`}
          onClick={toggleUserMic}
          title={micActive ? 'Stop Listening' : 'Speak into Microphone'}
        >
          {micActive ? <Mic size={19} /> : <MicOff size={19} />}
          <span>{micActive ? 'Listening' : 'Speak'}</span>
        </button>

        <button
          type="button"
          className={`vgd-ctrl-btn ${!cameraOn ? 'off' : ''}`}
          onClick={() => initCamera(!cameraOn)}
        >
          {cameraOn ? <Camera size={19} /> : <CameraOff size={19} />}
          <span>{cameraOn ? 'Cam On' : 'Cam Off'}</span>
        </button>

        <button
          type="button"
          className={`vgd-ctrl-btn ${handRaised ? 'active-amber' : ''}`}
          onClick={() => {
            setHandRaised((v) => {
              const next = !v;
              if (next && autoLoopTimerRef.current) {
                window.clearTimeout(autoLoopTimerRef.current);
              }
              return next;
            });
          }}
        >
          <Hand size={19} />
          <span>{handRaised ? 'Your Turn' : 'Raise Hand'}</span>
        </button>

        <button
          type="button"
          className={`vgd-ctrl-btn ${aiPaused ? 'active-amber' : ''}`}
          onClick={() => {
            setAiPaused((v) => {
              const next = !v;
              if (!next && session) scheduleNextAiTurn(session.id, 1200);
              return next;
            });
          }}
        >
          {aiPaused ? <Play size={19} /> : <Pause size={19} />}
          <span>{aiPaused ? 'Resume AI' : 'Pause AI'}</span>
        </button>

        <button
          type="button"
          className={`vgd-ctrl-btn ${!ttsEnabled ? 'off' : ''}`}
          onClick={() => {
            setTtsEnabled((v) => {
              if (v && 'speechSynthesis' in window) window.speechSynthesis.cancel();
              return !v;
            });
          }}
        >
          {ttsEnabled ? <Volume2 size={19} /> : <VolumeX size={19} />}
          <span>{ttsEnabled ? 'Voices On' : 'Muted'}</span>
        </button>

        <button
          type="button"
          className="vgd-ctrl-btn danger"
          disabled={busy}
          onClick={handleEndSession}
        >
          <Square size={17} />
          <span>End &amp; Evaluate</span>
        </button>

        {session && (
          <button
            type="button"
            className="vgd-ctrl-btn"
            disabled={isAiThinking}
            onClick={() => runNextAiTurn(session.id)}
          >
            <CheckCircle2 size={18} />
            <span>Next Speaker</span>
          </button>
        )}
      </div>
    </div>
  );
}
