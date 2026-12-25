import { useEffect, useState } from 'react';
import { History, Lightbulb, Send, Sparkles } from 'lucide-react';
import {
  fetchHRCategories,
  fetchHRHistory,
  fetchHRQuestions,
  fetchHRStats,
  submitHRAnswer,
} from '../api/hrInterview';
import type { HRQuestion, HRStats, InterviewResult } from '../api/hrInterview';

export default function HRInterviewModule() {
  const [tab, setTab] = useState<'practice' | 'history'>('practice');
  const [categories, setCategories] = useState<string[]>([]);
  const [category, setCategory] = useState('All');
  const [questions, setQuestions] = useState<HRQuestion[]>([]);
  const [selected, setSelected] = useState<HRQuestion | null>(null);
  const [answer, setAnswer] = useState('');
  const [result, setResult] = useState<InterviewResult | null>(null);
  const [stats, setStats] = useState<HRStats | null>(null);
  const [history, setHistory] = useState<InterviewResult[]>([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  async function loadQuestions(cat = category) {
    setLoading(true);
    setError('');
    try {
      const qs = await fetchHRQuestions(cat);
      setQuestions(qs);
      setSelected(qs[0] || null);
      setAnswer('');
      setResult(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load HR questions.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    Promise.all([fetchHRCategories(), fetchHRStats(), fetchHRHistory()])
      .then(([cats, s, h]) => {
        setCategories(cats);
        setStats(s);
        setHistory(h);
      })
      .catch(() => {});
    loadQuestions('All');
  }, []);

  const wordCount = answer.trim() ? answer.trim().split(/\s+/).length : 0;

  async function handleSubmit() {
    if (!selected) return;
    if (answer.trim().length < 15) {
      setError('Please write at least 15 characters for a meaningful evaluation.');
      return;
    }
    setSubmitting(true);
    setError('');
    try {
      const res = await submitHRAnswer({
        question_id: selected.id,
        answer: answer.trim(),
      });
      setResult(res);
      const [s, h] = await Promise.all([fetchHRStats(), fetchHRHistory()]);
      setStats(s);
      setHistory(h);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to evaluate answer.');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>HR Interview Coach</h1>
          <p>Practice behavioral &amp; situational questions with instant STAR-method feedback.</p>
        </div>
        <div className="tab-bar">
          <button
            type="button"
            className={`tab-btn ${tab === 'practice' ? 'active' : ''}`}
            onClick={() => setTab('practice')}
          >
            Mock Interview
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
        <div className="grid-4 mb-3">
          <div className="stat-card">
            <div className="stat-label">Answers Submitted</div>
            <div className="stat-value">{stats.total_answers}</div>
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
          <div className="stat-card">
            <div className="stat-label">Categories Covered</div>
            <div className="stat-value">{stats.categories_practiced}</div>
          </div>
        </div>
      )}

      {error && <div className="alert alert-error">{error}</div>}

      {tab === 'practice' ? (
        <div className="split-layout">
          <div className="card">
            <div className="flex-between mb-2">
              <h3 className="card-title" style={{ margin: 0 }}>
                Interview Questions
              </h3>
              <select
                className="select"
                style={{ width: 'auto', padding: '5px 10px', fontSize: '0.82rem' }}
                value={category}
                onChange={(e) => {
                  setCategory(e.target.value);
                  loadQuestions(e.target.value);
                }}
              >
                <option value="All">All Categories</option>
                {categories.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </div>

            {loading ? (
              <div className="empty-state">Loading questions...</div>
            ) : (
              <div className="selectable-list">
                {questions.map((q) => (
                  <button
                    key={q.id}
                    type="button"
                    className={`selectable-item ${selected?.id === q.id ? 'active' : ''}`}
                    onClick={() => {
                      setSelected(q);
                      setResult(null);
                      setError('');
                    }}
                  >
                    <div className="flex-between mb-2">
                      <span className="badge badge-primary">{q.category}</span>
                      <span
                        className={`badge ${
                          q.difficulty_level === 'Easy'
                            ? 'badge-easy'
                            : q.difficulty_level === 'Hard'
                            ? 'badge-hard'
                            : 'badge-medium'
                        }`}
                      >
                        {q.difficulty_level}
                      </span>
                    </div>
                    <div style={{ fontWeight: 600, fontSize: '0.91rem' }}>{q.question}</div>
                  </button>
                ))}
              </div>
            )}
          </div>

          <div style={{ display: 'grid', gap: 18 }}>
            {selected && (
              <div className="card">
                <div className="flex-row mb-2">
                  <span className="badge badge-primary">{selected.category}</span>
                  <span
                    className={`badge ${
                      selected.difficulty_level === 'Easy'
                        ? 'badge-easy'
                        : selected.difficulty_level === 'Hard'
                        ? 'badge-hard'
                        : 'badge-medium'
                    }`}
                  >
                    {selected.difficulty_level}
                  </span>
                </div>

                <h3 style={{ fontSize: '1.15rem', fontWeight: 700, lineHeight: 1.45 }}>
                  {selected.question}
                </h3>

                {selected.sample_tips && (
                  <div className="alert alert-info mt-3">
                    <Lightbulb size={16} style={{ flexShrink: 0, marginTop: 2 }} />
                    <div>
                      <strong>Coaching Tip:</strong> {selected.sample_tips}
                    </div>
                  </div>
                )}

                <div className="form-group mt-2">
                  <div className="flex-between">
                    <label htmlFor="hr-answer">Your Answer</label>
                    <span className="text-muted text-sm">{wordCount} words (aim for 70–180)</span>
                  </div>
                  <textarea
                    id="hr-answer"
                    className="textarea"
                    style={{ minHeight: 170 }}
                    placeholder="Situation: Describe the context...&#10;Task: What was your responsibility?&#10;Action: What exact steps did you take?&#10;Result: What measurable outcome did you achieve?"
                    value={answer}
                    onChange={(e) => setAnswer(e.target.value)}
                  />
                </div>

                <div className="flex-between">
                  <button
                    type="button"
                    className="btn btn-ghost btn-sm"
                    onClick={() => {
                      setAnswer('');
                      setResult(null);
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
                    {submitting ? 'Scoring...' : 'Score My Answer'}
                  </button>
                </div>
              </div>
            )}

            {result && (
              <div className="card">
                <div className="flex-between mb-3">
                  <h3 className="card-title" style={{ margin: 0 }}>
                    <Sparkles size={18} color="#4f46e5" /> Interview Feedback
                  </h3>
                  <span
                    className={`badge ${
                      result.score >= 80
                        ? 'badge-success'
                        : result.score >= 60
                        ? 'badge-primary'
                        : 'badge-warning'
                    }`}
                    style={{ fontSize: '0.95rem', padding: '5px 12px' }}
                  >
                    {result.score}/100
                  </span>
                </div>

                <p className="text-muted mb-3">{result.feedback}</p>

                <div className="grid-2">
                  <div>
                    <h4 style={{ fontSize: '0.88rem', color: 'var(--success)', marginBottom: 8 }}>
                      What Worked Well
                    </h4>
                    <ul className="feedback-bullets">
                      {result.strengths.map((s, i) => (
                        <li key={i}>{s}</li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <h4 style={{ fontSize: '0.88rem', color: 'var(--warning)', marginBottom: 8 }}>
                      Next-Level Improvements
                    </h4>
                    <ul className="feedback-bullets">
                      {result.improvements.map((s, i) => (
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
          <h3 className="card-title">Past HR Answers</h3>
          {history.length === 0 ? (
            <div className="empty-state">No HR answers submitted yet.</div>
          ) : (
            <div className="activity-list">
              {history.map((item) => (
                <div key={item.id} className="activity-row" style={{ alignItems: 'flex-start' }}>
                  <div style={{ flex: 1 }}>
                    <div style={{ fontWeight: 700, fontSize: '0.92rem' }}>{item.question_text}</div>
                    <div className="text-muted text-sm mt-1">
                      {item.category} • {item.feedback}
                    </div>
                  </div>
                  <span className="badge badge-primary">{item.score}/100</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
