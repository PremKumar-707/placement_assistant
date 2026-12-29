import { useEffect, useMemo, useRef, useState } from 'react';
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  Award,
  BarChart3,
  BookOpen,
  CheckCircle2,
  Clock,
  Flag,
  History,
  Play,
  RotateCcw,
  Send,
  TrendingUp,
  XCircle,
} from 'lucide-react';
import {
  fetchSyllabusMockDetail,
  fetchSyllabusMockHistory,
  startSyllabusMockTest,
  submitSyllabusMockTest,
} from '../api/syllabus';
import type {
  SyllabusMockHistoryItem,
  SyllabusMockStartResponse,
  SyllabusMockTestResult,
} from '../api/syllabus';

interface SyllabusMockTestProps {
  onOpenTopic: (slug: string) => void;
  onProgressChanged: () => void;
}

type MockPhase = 'setup' | 'active' | 'result';
type ReviewFilter = 'all' | 'correct' | 'wrong' | 'skipped';

const CATEGORIES = [
  'All',
  'Quantitative Aptitude',
  'Logical Reasoning',
  'Verbal Ability',
];

const QUESTION_COUNTS = [10, 15, 20];
const DIFFICULTIES = ['All', 'Easy', 'Medium', 'Hard'];

function formatTime(totalSeconds: number): string {
  const s = Math.max(0, Math.floor(totalSeconds));
  const mins = Math.floor(s / 60);
  const secs = s % 60;
  return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

function verdictBadge(verdict: string): string {
  if (verdict === 'Placement Ready') return 'badge badge-success';
  if (verdict === 'Strong Performance') return 'badge badge-primary';
  if (verdict === 'Good Progress') return 'badge badge-warning';
  return 'badge badge-danger';
}

export default function SyllabusMockTest({
  onOpenTopic,
  onProgressChanged,
}: SyllabusMockTestProps) {
  const [phase, setPhase] = useState<MockPhase>('setup');
  const [category, setCategory] = useState('All');
  const [difficulty, setDifficulty] = useState('All');
  const [questionCount, setQuestionCount] = useState(10);

  const [history, setHistory] = useState<SyllabusMockHistoryItem[]>([]);
  const [loadingHistory, setLoadingHistory] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  // Active test state
  const [activeTest, setActiveTest] = useState<SyllabusMockStartResponse | null>(null);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [flagged, setFlagged] = useState<Record<number, boolean>>({});
  const [timeLeft, setTimeLeft] = useState(0);
  const [startedAt, setStartedAt] = useState<number>(0);
  const autoSubmittedRef = useRef(false);

  // Result state
  const [result, setResult] = useState<SyllabusMockTestResult | null>(null);
  const [reviewFilter, setReviewFilter] = useState<ReviewFilter>('all');

  async function loadHistory() {
    setLoadingHistory(true);
    try {
      const items = await fetchSyllabusMockHistory();
      setHistory(items);
    } catch {
      // ignore silently on initial setup
    } finally {
      setLoadingHistory(false);
    }
  }

  useEffect(() => {
    loadHistory();
  }, []);

  async function handleStartTest() {
    setBusy(true);
    setError('');
    try {
      const res = await startSyllabusMockTest({
        category,
        difficulty,
        question_count: questionCount,
      });
      setActiveTest(res);
      setCurrentIdx(0);
      setAnswers({});
      setFlagged({});
      setTimeLeft(res.duration_seconds);
      setStartedAt(Date.now());
      autoSubmittedRef.current = false;
      setPhase('active');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to start mock test.');
    } finally {
      setBusy(false);
    }
  }

  async function submitCurrentTest() {
    if (!activeTest || busy) return;
    setBusy(true);
    setError('');
    const elapsedSeconds = Math.min(
      activeTest.duration_seconds,
      Math.max(1, Math.round((Date.now() - startedAt) / 1000))
    );
    try {
      const res = await submitSyllabusMockTest({
        title: activeTest.title,
        category: activeTest.category,
        time_taken_seconds: elapsedSeconds,
        answers: activeTest.questions.map((q) => ({
          question_id: q.id,
          selected_answer: answers[q.id] || null,
        })),
      });
      setResult(res);
      setReviewFilter('all');
      setPhase('result');
      onProgressChanged();
      loadHistory();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to submit mock test.');
    } finally {
      setBusy(false);
    }
  }

  // Countdown timer during active test
  useEffect(() => {
    if (phase !== 'active' || !activeTest) return;
    const id = window.setInterval(() => {
      setTimeLeft((prev) => {
        if (prev <= 1) {
          window.clearInterval(id);
          if (!autoSubmittedRef.current) {
            autoSubmittedRef.current = true;
            void submitCurrentTest();
          }
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => window.clearInterval(id);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [phase, activeTest]);

  async function handleViewHistoryReport(testId: number) {
    setBusy(true);
    setError('');
    try {
      const detail = await fetchSyllabusMockDetail(testId);
      setResult(detail);
      setReviewFilter('all');
      setPhase('result');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not load mock test report.');
    } finally {
      setBusy(false);
    }
  }

  const filteredReviews = useMemo(() => {
    if (!result) return [];
    return result.answers_detail.filter((a) => {
      if (reviewFilter === 'correct') return a.is_correct;
      if (reviewFilter === 'wrong') return Boolean(a.selected_answer) && !a.is_correct;
      if (reviewFilter === 'skipped') return !a.selected_answer;
      return true;
    });
  }, [result, reviewFilter]);

  // --- SETUP SCREEN ---
  if (phase === 'setup') {
    const avgScore =
      history.length > 0
        ? Math.round(
            (history.reduce((sum, h) => sum + h.score_percent, 0) / history.length) * 10
          ) / 10
        : 0;
    const bestScore =
      history.length > 0 ? Math.max(...history.map((h) => h.score_percent)) : 0;

    return (
      <div className="syl-animate" style={{ display: 'grid', gap: 18 }}>
        {error && <div className="alert alert-error">{error}</div>}

        <div className="grid-3">
          <div className="stat-card">
            <div className="stat-label">Mock Tests Completed</div>
            <div className="stat-value">{history.length}</div>
            <div className="stat-sub">Saved to your profile</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Average Score</div>
            <div className="stat-value" style={{ color: 'var(--primary)' }}>
              {avgScore}%
            </div>
            <div className="stat-sub">Across all mock attempts</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Personal Best</div>
            <div className="stat-value" style={{ color: 'var(--success)' }}>
              {bestScore}%
            </div>
            <div className="stat-sub">Highest mock score</div>
          </div>
        </div>

        <div className="split-layout">
          <div className="card">
            <h3 className="card-title">
              <Play size={18} color="#4f46e5" /> Configure Your Mock Test
            </h3>
            <p className="text-muted text-sm mb-3">
              Simulate placement exam pressure with a timed quiz, instant grading, and topic-wise performance analytics.
            </p>

            <div className="form-group">
              <label>Test Scope / Category</label>
              <div className="syl-chip-row">
                {CATEGORIES.map((cat) => (
                  <button
                    key={cat}
                    type="button"
                    className={`syl-filter-chip ${category === cat ? 'active' : ''}`}
                    onClick={() => setCategory(cat)}
                  >
                    {cat === 'All' ? 'Full Aptitude (Mixed)' : cat}
                  </button>
                ))}
              </div>
            </div>

            <div className="grid-2">
              <div className="form-group">
                <label>Number of Questions</label>
                <div className="syl-chip-row">
                  {QUESTION_COUNTS.map((cnt) => (
                    <button
                      key={cnt}
                      type="button"
                      className={`syl-filter-chip ${questionCount === cnt ? 'active' : ''}`}
                      onClick={() => setQuestionCount(cnt)}
                    >
                      {cnt} Qs ({Math.round((cnt * 75) / 60)} min)
                    </button>
                  ))}
                </div>
              </div>

              <div className="form-group">
                <label htmlFor="mock-difficulty">Difficulty Level</label>
                <select
                  id="mock-difficulty"
                  className="select"
                  value={difficulty}
                  onChange={(e) => setDifficulty(e.target.value)}
                >
                  {DIFFICULTIES.map((d) => (
                    <option key={d} value={d}>
                      {d === 'All' ? 'Balanced (All Levels)' : d}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="alert alert-info mt-1" style={{ marginBottom: 16 }}>
              <Clock size={16} style={{ flexShrink: 0, marginTop: 2 }} />
              <span>
                You will get <strong>75 seconds per question</strong>, can flag questions for review, and navigate freely using the question palette. Test auto-submits when time runs out.
              </span>
            </div>

            <button
              type="button"
              className="btn btn-primary btn-full"
              disabled={busy}
              onClick={handleStartTest}
              style={{ padding: '12px 18px', fontSize: '0.96rem' }}
            >
              {busy ? <span className="spinner" /> : <Play size={16} />}
              Start Timed Mock Test
            </button>
          </div>

          <div className="card">
            <h3 className="card-title">
              <History size={18} color="#64748b" /> Recent Test Attempts
            </h3>
            {loadingHistory ? (
              <div className="empty-state" style={{ padding: 24 }}>
                <div className="spinner-dark" style={{ margin: '0 auto 10px' }} />
                Loading test history...
              </div>
            ) : history.length === 0 ? (
              <div className="empty-state" style={{ padding: '32px 16px' }}>
                No mock tests taken yet. Start your first test to unlock detailed analytics!
              </div>
            ) : (
              <div style={{ display: 'grid', gap: 9, maxHeight: 340, overflowY: 'auto' }}>
                {history.map((item) => (
                  <button
                    key={item.id}
                    type="button"
                    className="syl-history-row"
                    disabled={busy}
                    onClick={() => handleViewHistoryReport(item.id)}
                  >
                    <div style={{ minWidth: 0, flex: 1 }}>
                      <div style={{ fontWeight: 700, fontSize: '0.9rem' }}>{item.title}</div>
                      <div className="text-muted text-sm">
                        {item.correct_count}/{item.total_questions} correct •{' '}
                        {formatTime(item.time_taken_seconds)}
                      </div>
                    </div>
                    <div style={{ textAlign: 'right' }}>
                      <div style={{ fontWeight: 800, fontSize: '1.05rem', color: 'var(--primary)' }}>
                        {item.score_percent}%
                      </div>
                      <span className={verdictBadge(item.verdict)}>{item.verdict}</span>
                    </div>
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    );
  }

  // --- ACTIVE TEST SCREEN ---
  if (phase === 'active' && activeTest) {
    const q = activeTest.questions[currentIdx];
    const answeredCount = Object.keys(answers).length;
    const flaggedCount = Object.values(flagged).filter(Boolean).length;
    const unansweredCount = activeTest.total_questions - answeredCount;
    const isLowTime = timeLeft <= 60;
    const options = [
      { key: 'A', label: q.option_a },
      { key: 'B', label: q.option_b },
      { key: 'C', label: q.option_c },
      { key: 'D', label: q.option_d },
    ];

    function handleConfirmSubmit() {
      if (unansweredCount > 0) {
        const ok = window.confirm(
          `You still have ${unansweredCount} unanswered question(s). Submit test now?`
        );
        if (!ok) return;
      }
      void submitCurrentTest();
    }

    return (
      <div className="syl-animate">
        {error && <div className="alert alert-error">{error}</div>}

        <div className="card mb-3 flex-between" style={{ padding: '14px 20px', flexWrap: 'wrap' }}>
          <div>
            <div style={{ fontWeight: 800, fontSize: '1.02rem' }}>{activeTest.title}</div>
            <div className="text-muted text-sm">
              Answered {answeredCount} of {activeTest.total_questions} • Flagged: {flaggedCount}
            </div>
          </div>

          <div className="flex-row">
            <span className={`syl-timer-pill ${isLowTime ? 'warning' : ''}`}>
              <Clock size={15} /> {formatTime(timeLeft)}
            </span>
            <button
              type="button"
              className="btn btn-success btn-sm"
              disabled={busy}
              onClick={handleConfirmSubmit}
            >
              {busy ? <span className="spinner" /> : <Send size={14} />}
              Submit Test
            </button>
          </div>
        </div>

        <div className="syl-mock-layout">
          <div className="card">
            <div className="flex-between mb-2" style={{ flexWrap: 'wrap' }}>
              <div className="flex-row">
                <span className="badge badge-primary">{q.category}</span>
                <span className="badge badge-neutral">{q.topic_title}</span>
                <span className="badge badge-neutral">{q.difficulty_level}</span>
              </div>
              <button
                type="button"
                className={`btn btn-sm ${flagged[q.id] ? 'btn-primary' : 'btn-secondary'}`}
                onClick={() => setFlagged((prev) => ({ ...prev, [q.id]: !prev[q.id] }))}
              >
                <Flag size={13} /> {flagged[q.id] ? 'Flagged' : 'Mark for Review'}
              </button>
            </div>

            <div className="progress-track mb-3">
              <div
                className="progress-fill"
                style={{
                  width: `${((currentIdx + 1) / activeTest.total_questions) * 100}%`,
                }}
              />
            </div>

            <div className="text-muted text-sm mb-2">
              Question {currentIdx + 1} of {activeTest.total_questions}
            </div>
            <h2
              style={{
                fontSize: '1.12rem',
                fontWeight: 600,
                lineHeight: 1.58,
                whiteSpace: 'pre-line',
              }}
            >
              {q.question}
            </h2>

            <div className="option-list">
              {options.map((opt) => (
                <button
                  key={opt.key}
                  type="button"
                  className={`option-btn ${answers[q.id] === opt.key ? 'selected' : ''}`}
                  onClick={() => setAnswers((prev) => ({ ...prev, [q.id]: opt.key }))}
                >
                  <span className="option-letter">{opt.key}</span>
                  <span>{opt.label}</span>
                </button>
              ))}
            </div>

            <div className="flex-between mt-2" style={{ flexWrap: 'wrap', gap: 10 }}>
              <div className="flex-row">
                <button
                  type="button"
                  className="btn btn-secondary btn-sm"
                  disabled={currentIdx === 0}
                  onClick={() => setCurrentIdx((i) => Math.max(0, i - 1))}
                >
                  <ArrowLeft size={14} /> Previous
                </button>
                {answers[q.id] && (
                  <button
                    type="button"
                    className="btn btn-ghost btn-sm"
                    onClick={() =>
                      setAnswers((prev) => {
                        const next = { ...prev };
                        delete next[q.id];
                        return next;
                      })
                    }
                  >
                    Clear Selection
                  </button>
                )}
              </div>

              {currentIdx + 1 < activeTest.total_questions ? (
                <button
                  type="button"
                  className="btn btn-primary btn-sm"
                  onClick={() => setCurrentIdx((i) => i + 1)}
                >
                  Next <ArrowRight size={14} />
                </button>
              ) : (
                <button
                  type="button"
                  className="btn btn-success btn-sm"
                  disabled={busy}
                  onClick={handleConfirmSubmit}
                >
                  Finish &amp; Submit <Send size={14} />
                </button>
              )}
            </div>
          </div>

          {/* Question Palette */}
          <div className="card">
            <h3 className="card-title" style={{ marginBottom: 4 }}>
              Question Palette
            </h3>
            <p className="text-muted text-sm">Jump directly to any question.</p>

            <div className="syl-palette-grid">
              {activeTest.questions.map((item, idx) => {
                let cls = 'syl-palette-btn';
                if (idx === currentIdx) cls += ' current';
                else if (flagged[item.id]) cls += ' flagged';
                else if (answers[item.id]) cls += ' answered';
                return (
                  <button
                    key={item.id}
                    type="button"
                    className={cls}
                    onClick={() => setCurrentIdx(idx)}
                  >
                    {idx + 1}
                  </button>
                );
              })}
            </div>

            <div className="syl-legend-row mb-3">
              <span>
                <span className="syl-legend-dot" style={{ background: 'var(--primary)' }} />
                Current
              </span>
              <span>
                <span className="syl-legend-dot" style={{ background: '#6ee7b7' }} />
                Answered ({answeredCount})
              </span>
              <span>
                <span className="syl-legend-dot" style={{ background: '#fcd34d' }} />
                Flagged ({flaggedCount})
              </span>
              <span>
                <span className="syl-legend-dot" style={{ background: '#e2e8f0' }} />
                Left ({unansweredCount})
              </span>
            </div>

            <button
              type="button"
              className="btn btn-secondary btn-full btn-sm"
              onClick={() => {
                if (window.confirm('Exit this mock test? Current progress will not be saved.')) {
                  setActiveTest(null);
                  setPhase('setup');
                }
              }}
            >
              Cancel Test
            </button>
          </div>
        </div>
      </div>
    );
  }

  // --- RESULT & PERFORMANCE ANALYSIS SCREEN ---
  if (phase === 'result' && result) {
    return (
      <div className="syl-animate" style={{ display: 'grid', gap: 18 }}>
        <div className="flex-between" style={{ flexWrap: 'wrap' }}>
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={() => setPhase('setup')}
          >
            <ArrowLeft size={15} /> All Mock Tests
          </button>
          <button type="button" className="btn btn-primary btn-sm" onClick={() => setPhase('setup')}>
            <RotateCcw size={14} /> Take Another Mock Test
          </button>
        </div>

        {/* Hero Score Card */}
        <section className="syl-hero" style={{ marginBottom: 0 }}>
          <div className="syl-hero-top">
            <div>
              <span
                className="badge"
                style={{
                  background: 'rgba(255,255,255,0.18)',
                  color: '#fff',
                  marginBottom: 8,
                }}
              >
                <Award size={13} /> {result.verdict}
              </span>
              <h2>{result.title} — Performance Report</h2>
              <p>
                You answered <strong>{result.correct_count}</strong> out of{' '}
                <strong>{result.total_questions}</strong> questions correctly in{' '}
                <strong>{formatTime(result.time_taken_seconds)}</strong> ({result.avg_time_per_question}s avg/question).
              </p>
            </div>
            <div className="syl-score-ring">
              <strong>{result.score_percent}%</strong>
              <span>Score</span>
            </div>
          </div>

          <div className="syl-hero-stats">
            <div className="syl-hero-stat">
              <div className="syl-hero-stat-label">Correct</div>
              <div className="syl-hero-stat-val" style={{ color: '#6ee7b7' }}>
                {result.correct_count}
              </div>
            </div>
            <div className="syl-hero-stat">
              <div className="syl-hero-stat-label">Incorrect</div>
              <div className="syl-hero-stat-val" style={{ color: '#fca5a5' }}>
                {result.incorrect_count}
              </div>
            </div>
            <div className="syl-hero-stat">
              <div className="syl-hero-stat-label">Skipped</div>
              <div className="syl-hero-stat-val" style={{ color: '#fde68a' }}>
                {result.skipped_count}
              </div>
            </div>
            <div className="syl-hero-stat">
              <div className="syl-hero-stat-label">Accuracy (Attempted)</div>
              <div className="syl-hero-stat-val">{result.accuracy_percent}%</div>
            </div>
          </div>
        </section>

        {/* Category + Topic Breakdown */}
        <div className="grid-2">
          <div className="card">
            <h3 className="card-title">
              <BarChart3 size={18} color="#4f46e5" /> Category-Wise Breakdown
            </h3>
            <div style={{ display: 'grid', gap: 14 }}>
              {result.category_breakdown.map((c) => {
                const color =
                  c.accuracy >= 70
                    ? 'var(--success)'
                    : c.accuracy >= 50
                    ? 'var(--warning)'
                    : 'var(--danger)';
                return (
                  <div key={c.name}>
                    <div className="flex-between text-sm mb-2">
                      <span style={{ fontWeight: 700 }}>{c.name}</span>
                      <span className="text-muted">
                        {c.correct}/{c.total} ({c.accuracy}%)
                      </span>
                    </div>
                    <div className="progress-track">
                      <div
                        className="progress-fill"
                        style={{ width: `${c.accuracy}%`, background: color }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>

            <div className="grid-2 mt-3" style={{ gap: 10 }}>
              <div
                style={{
                  padding: 12,
                  borderRadius: 10,
                  background: 'var(--success-soft)',
                  border: '1px solid #a7f3d0',
                }}
              >
                <div
                  className="flex-row text-sm"
                  style={{ fontWeight: 700, color: '#065f46', marginBottom: 4 }}
                >
                  <TrendingUp size={14} /> Strong Areas
                </div>
                <div className="text-sm" style={{ color: '#047857' }}>
                  {result.strong_topics.length > 0
                    ? result.strong_topics.join(', ')
                    : 'Keep practicing to build strong areas.'}
                </div>
              </div>

              <div
                style={{
                  padding: 12,
                  borderRadius: 10,
                  background: 'var(--warning-soft)',
                  border: '1px solid #fde68a',
                }}
              >
                <div
                  className="flex-row text-sm"
                  style={{ fontWeight: 700, color: '#92400e', marginBottom: 4 }}
                >
                  <AlertTriangle size={14} /> Focus Next
                </div>
                <div className="text-sm" style={{ color: '#b45309' }}>
                  {result.weak_topics.length > 0
                    ? result.weak_topics.join(', ')
                    : 'Great balance across all topics!'}
                </div>
              </div>
            </div>
          </div>

          <div className="card">
            <h3 className="card-title">
              <BookOpen size={18} color="#059669" /> Topic-Wise Mastery
            </h3>
            <div style={{ display: 'grid', gap: 10, maxHeight: 310, overflowY: 'auto' }}>
              {result.topic_breakdown.map((t) => {
                const color =
                  t.accuracy >= 70
                    ? 'var(--success)'
                    : t.accuracy >= 50
                    ? 'var(--warning)'
                    : 'var(--danger)';
                return (
                  <div
                    key={t.slug || t.name}
                    style={{
                      padding: '10px 12px',
                      borderRadius: 10,
                      border: '1px solid var(--border)',
                      background: 'var(--surface-subtle)',
                    }}
                  >
                    <div className="flex-between text-sm mb-2">
                      <div>
                        <span style={{ fontWeight: 700 }}>{t.name}</span>
                        {t.category && (
                          <span className="text-muted" style={{ marginLeft: 6, fontSize: '0.76rem' }}>
                            • {t.category}
                          </span>
                        )}
                      </div>
                      <span style={{ fontWeight: 700, color }}>
                        {t.correct}/{t.total} ({t.accuracy}%)
                      </span>
                    </div>
                    <div className="flex-between" style={{ gap: 10 }}>
                      <div className="progress-track" style={{ flex: 1 }}>
                        <div
                          className="progress-fill"
                          style={{ width: `${t.accuracy}%`, background: color }}
                        />
                      </div>
                      {t.slug && t.accuracy < 70 && (
                        <button
                          type="button"
                          className="link-btn text-sm"
                          onClick={() => onOpenTopic(t.slug!)}
                        >
                          Revise →
                        </button>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* Question-by-Question Review */}
        <div className="card">
          <div className="flex-between mb-3" style={{ flexWrap: 'wrap', gap: 10 }}>
            <h3 className="card-title" style={{ marginBottom: 0 }}>
              Detailed Answer Review &amp; Explanations
            </h3>
            <div className="syl-chip-row">
              {(
                [
                  { id: 'all', label: `All (${result.total_questions})` },
                  { id: 'correct', label: `Correct (${result.correct_count})` },
                  { id: 'wrong', label: `Wrong (${result.incorrect_count})` },
                  { id: 'skipped', label: `Skipped (${result.skipped_count})` },
                ] as { id: ReviewFilter; label: string }[]
              ).map((f) => (
                <button
                  key={f.id}
                  type="button"
                  className={`syl-filter-chip ${reviewFilter === f.id ? 'active' : ''}`}
                  onClick={() => setReviewFilter(f.id)}
                >
                  {f.label}
                </button>
              ))}
            </div>
          </div>

          {filteredReviews.length === 0 ? (
            <div className="empty-state" style={{ padding: 24 }}>
              No questions in this filter category.
            </div>
          ) : (
            <div style={{ display: 'grid', gap: 14 }}>
              {filteredReviews.map((item, idx) => {
                const options = [
                  { key: 'A', label: item.option_a },
                  { key: 'B', label: item.option_b },
                  { key: 'C', label: item.option_c },
                  { key: 'D', label: item.option_d },
                ];
                return (
                  <div
                    key={item.question_id}
                    className={`syl-mcq-card ${
                      item.is_correct
                        ? 'is-correct'
                        : item.selected_answer
                        ? 'is-wrong'
                        : ''
                    }`}
                    style={{ padding: 16 }}
                  >
                    <div className="flex-between mb-2" style={{ flexWrap: 'wrap' }}>
                      <div className="flex-row">
                        <span className="badge badge-neutral">Q{idx + 1}</span>
                        <span className="badge badge-primary">{item.topic_title}</span>
                        <span className="badge badge-neutral">{item.difficulty_level}</span>
                      </div>
                      <span
                        className={`badge ${
                          item.is_correct
                            ? 'badge-success'
                            : item.selected_answer
                            ? 'badge-danger'
                            : 'badge-warning'
                        }`}
                      >
                        {item.is_correct
                          ? 'Correct'
                          : item.selected_answer
                          ? 'Incorrect'
                          : 'Skipped'}
                      </span>
                    </div>

                    <p style={{ fontWeight: 600, whiteSpace: 'pre-line', marginBottom: 10 }}>
                      {item.question}
                    </p>

                    <div className="option-list" style={{ margin: '10px 0' }}>
                      {options.map((opt) => {
                        let cls = 'option-btn';
                        if (opt.key === item.correct_answer) cls += ' correct';
                        else if (opt.key === item.selected_answer && !item.is_correct)
                          cls += ' wrong';
                        return (
                          <div
                            key={opt.key}
                            className={cls}
                            style={{ cursor: 'default', padding: '9px 13px' }}
                          >
                            <span className="option-letter">{opt.key}</span>
                            <span style={{ fontSize: '0.9rem' }}>{opt.label}</span>
                          </div>
                        );
                      })}
                    </div>

                    <div
                      className={`alert ${
                        item.is_correct
                          ? 'alert-success'
                          : item.selected_answer
                          ? 'alert-error'
                          : 'alert-info'
                      }`}
                      style={{ marginBottom: 0, flexDirection: 'column', gap: 4 }}
                    >
                      <div className="flex-row" style={{ fontWeight: 700 }}>
                        {item.is_correct ? <CheckCircle2 size={15} /> : <XCircle size={15} />}
                        <span>
                          Your answer: {item.selected_answer || 'Skipped'} • Correct answer:{' '}
                          {item.correct_answer}
                        </span>
                      </div>
                      {item.explanation && <div>{item.explanation}</div>}
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>
    );
  }

  return null;
}
