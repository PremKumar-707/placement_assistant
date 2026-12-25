import { useEffect, useRef, useState } from 'react';
import { History, Mic, MicOff, Send, Sparkles } from 'lucide-react';
import { fetchGDHistory, fetchGDStats, fetchGDTopics, submitGDResponse } from '../api/gd';
import type { GDFeedback, GDStats, GDTopic } from '../api/gd';

interface SpeechRecognitionInstance {
  continuous: boolean;
  interimResults: boolean;
  lang: string;
  onresult: ((event: { resultIndex: number; results: ArrayLike<ArrayLike<{ transcript: string }> & { isFinal: boolean }> }) => void) | null;
  onerror: (() => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
}

type SpeechCtor = new () => SpeechRecognitionInstance;

function getSpeechCtor(): SpeechCtor | null {
  const win = window as unknown as {
    SpeechRecognition?: SpeechCtor;
    webkitSpeechRecognition?: SpeechCtor;
  };
  return win.SpeechRecognition || win.webkitSpeechRecognition || null;
}

const RUBRIC_LABELS: { key: keyof GDFeedback; label: string }[] = [
  { key: 'communication', label: 'Communication' },
  { key: 'fluency', label: 'Fluency' },
  { key: 'grammar', label: 'Grammar' },
  { key: 'vocabulary', label: 'Vocabulary' },
  { key: 'confidence', label: 'Confidence' },
  { key: 'content_relevance', label: 'Relevance' },
  { key: 'participation', label: 'Participation' },
];

export default function GroupDiscussionModule() {
  const [tab, setTab] = useState<'practice' | 'history'>('practice');
  const [topics, setTopics] = useState<GDTopic[]>([]);
  const [selectedTopic, setSelectedTopic] = useState<GDTopic | null>(null);
  const [transcript, setTranscript] = useState('');
  const [feedback, setFeedback] = useState<GDFeedback | null>(null);
  const [stats, setStats] = useState<GDStats | null>(null);
  const [history, setHistory] = useState<GDFeedback[]>([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [recording, setRecording] = useState(false);
  const recognitionRef = useRef<SpeechRecognitionInstance | null>(null);

  useEffect(() => {
    Promise.all([fetchGDTopics(), fetchGDStats(), fetchGDHistory()])
      .then(([t, s, h]) => {
        setTopics(t);
        setSelectedTopic(t[0] || null);
        setStats(s);
        setHistory(h);
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load GD module.'))
      .finally(() => setLoading(false));

    return () => {
      recognitionRef.current?.stop();
    };
  }, []);

  const wordCount = transcript.trim() ? transcript.trim().split(/\s+/).length : 0;

  function toggleVoice() {
    if (recording) {
      recognitionRef.current?.stop();
      setRecording(false);
      return;
    }
    const Ctor = getSpeechCtor();
    if (!Ctor) {
      setError('Voice dictation is not supported in this browser. Type your response below instead.');
      return;
    }
    setError('');
    const rec = new Ctor();
    rec.continuous = true;
    rec.interimResults = false;
    rec.lang = 'en-US';
    rec.onresult = (event) => {
      let added = '';
      for (let i = event.resultIndex; i < event.results.length; i++) {
        if (event.results[i].isFinal) {
          added += event.results[i][0].transcript + ' ';
        }
      }
      if (added) {
        setTranscript((prev) => (prev ? `${prev.trim()} ${added.trim()}` : added.trim()));
      }
    };
    rec.onerror = () => setRecording(false);
    rec.onend = () => setRecording(false);
    recognitionRef.current = rec;
    rec.start();
    setRecording(true);
  }

  async function handleSubmit() {
    if (!selectedTopic) return;
    if (transcript.trim().length < 20) {
      setError('Please write or speak at least 20 characters so we can evaluate your response.');
      return;
    }
    setSubmitting(true);
    setError('');
    try {
      const res = await submitGDResponse({
        topic_id: selectedTopic.id,
        transcript: transcript.trim(),
      });
      setFeedback(res);
      const [s, h] = await Promise.all([fetchGDStats(), fetchGDHistory()]);
      setStats(s);
      setHistory(h);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Evaluation failed.');
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return (
      <div className="empty-state">
        <div className="spinner-dark" style={{ margin: '0 auto 12px' }} />
        Loading GD topics...
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Group Discussion Practice</h1>
          <p>Deliver structured arguments and receive instant 7-dimension AI rubric feedback.</p>
        </div>
        <div className="tab-bar">
          <button
            type="button"
            className={`tab-btn ${tab === 'practice' ? 'active' : ''}`}
            onClick={() => setTab('practice')}
          >
            Practice Room
          </button>
          <button
            type="button"
            className={`tab-btn ${tab === 'history' ? 'active' : ''}`}
            onClick={() => setTab('history')}
          >
            <History size={14} style={{ verticalAlign: '-2px', marginRight: 5 }} />
            History ({history.length})
          </button>
        </div>
      </div>

      {stats && (
        <div className="grid-3 mb-3">
          <div className="stat-card">
            <div className="stat-label">Sessions Completed</div>
            <div className="stat-value">{stats.total_sessions}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Average Score</div>
            <div className="stat-value" style={{ color: 'var(--primary)' }}>
              {stats.avg_score}/100
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Best Score</div>
            <div className="stat-value" style={{ color: 'var(--success)' }}>
              {stats.best_score}/100
            </div>
          </div>
        </div>
      )}

      {error && <div className="alert alert-error">{error}</div>}

      {tab === 'practice' ? (
        <div className="split-layout">
          <div className="card">
            <h3 className="card-title">Select a Topic</h3>
            <div className="selectable-list">
              {topics.map((t) => (
                <button
                  key={t.id}
                  type="button"
                  className={`selectable-item ${selectedTopic?.id === t.id ? 'active' : ''}`}
                  onClick={() => {
                    setSelectedTopic(t);
                    setFeedback(null);
                  }}
                >
                  <div className="flex-between mb-2">
                    <span className="badge badge-primary">{t.category}</span>
                    <span
                      className={`badge ${
                        t.difficulty_level === 'Easy'
                          ? 'badge-easy'
                          : t.difficulty_level === 'Hard'
                          ? 'badge-hard'
                          : 'badge-medium'
                      }`}
                    >
                      {t.difficulty_level}
                    </span>
                  </div>
                  <div style={{ fontWeight: 700, fontSize: '0.94rem' }}>{t.topic}</div>
                  <div className="text-muted text-sm mt-1">{t.description}</div>
                </button>
              ))}
            </div>
          </div>

          <div style={{ display: 'grid', gap: 18 }}>
            {selectedTopic && (
              <div className="card">
                <div className="flex-between mb-2">
                  <span className="badge badge-primary">{selectedTopic.category}</span>
                  <button type="button" className="btn btn-secondary btn-sm" onClick={toggleVoice}>
                    {recording ? <MicOff size={14} color="#dc2626" /> : <Mic size={14} />}
                    {recording ? 'Stop Recording' : 'Voice Input'}
                  </button>
                </div>
                <h3 style={{ fontSize: '1.12rem', fontWeight: 700 }}>{selectedTopic.topic}</h3>
                <p className="text-muted mt-1">{selectedTopic.description}</p>

                {selectedTopic.key_points.length > 0 && (
                  <div className="chip-list">
                    {selectedTopic.key_points.map((pt, i) => (
                      <span key={i} className="badge badge-neutral">
                        {pt}
                      </span>
                    ))}
                  </div>
                )}

                <div className="form-group mt-3">
                  <div className="flex-between">
                    <label htmlFor="gd-transcript">Your GD Contribution</label>
                    <span className="text-muted text-sm">{wordCount} words (target: 90–150)</span>
                  </div>
                  <textarea
                    id="gd-transcript"
                    className="textarea"
                    style={{ minHeight: 165 }}
                    placeholder="Open with a clear stance, support it with 2 concrete arguments or examples, acknowledge another viewpoint, and wrap up concisely..."
                    value={transcript}
                    onChange={(e) => setTranscript(e.target.value)}
                  />
                </div>

                <div className="flex-between">
                  <button
                    type="button"
                    className="btn btn-ghost btn-sm"
                    onClick={() => {
                      setTranscript('');
                      setFeedback(null);
                    }}
                  >
                    Clear
                  </button>
                  <button
                    type="button"
                    className="btn btn-primary"
                    disabled={submitting}
                    onClick={handleSubmit}
                  >
                    {submitting ? <span className="spinner" /> : <Send size={15} />}
                    {submitting ? 'Evaluating...' : 'Evaluate Response'}
                  </button>
                </div>
              </div>
            )}

            {feedback && (
              <div className="card">
                <div className="flex-between mb-3">
                  <h3 className="card-title" style={{ margin: 0 }}>
                    <Sparkles size={18} color="#4f46e5" /> AI Evaluation Report
                  </h3>
                  <span
                    className="badge badge-primary"
                    style={{ fontSize: '0.95rem', padding: '5px 12px' }}
                  >
                    {feedback.total_score}/100
                  </span>
                </div>

                <p className="text-muted mb-3">{feedback.summary}</p>

                <div className="mb-3">
                  {RUBRIC_LABELS.map(({ key, label }) => {
                    const val = Number(feedback[key] || 0);
                    return (
                      <div key={key} className="metric-row">
                        <span className="metric-name">{label}</span>
                        <div className="progress-track">
                          <div
                            className="progress-fill"
                            style={{
                              width: `${val * 10}%`,
                              background:
                                val >= 7.5 ? '#059669' : val >= 5.5 ? '#4f46e5' : '#d97706',
                            }}
                          />
                        </div>
                        <span className="metric-score">{val}/10</span>
                      </div>
                    );
                  })}
                </div>

                <div className="grid-2">
                  <div>
                    <h4 style={{ fontSize: '0.88rem', color: 'var(--success)', marginBottom: 8 }}>
                      Strengths
                    </h4>
                    <ul className="feedback-bullets">
                      {feedback.strengths.map((s, i) => (
                        <li key={i}>{s}</li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <h4 style={{ fontSize: '0.88rem', color: 'var(--warning)', marginBottom: 8 }}>
                      Areas to Improve
                    </h4>
                    <ul className="feedback-bullets">
                      {feedback.improvements.map((s, i) => (
                        <li key={i}>{s}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      ) : (
        <div className="card">
          <h3 className="card-title">Past GD Sessions</h3>
          {history.length === 0 ? (
            <div className="empty-state">No GD evaluations yet. Complete your first topic!</div>
          ) : (
            <div className="activity-list">
              {history.map((item) => (
                <div key={item.id} className="activity-row" style={{ alignItems: 'flex-start' }}>
                  <div style={{ flex: 1 }}>
                    <div style={{ fontWeight: 700, fontSize: '0.94rem' }}>{item.topic_title}</div>
                    <div className="text-muted text-sm mt-1">{item.summary}</div>
                  </div>
                  <span className="badge badge-primary">{item.total_score}/100</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
