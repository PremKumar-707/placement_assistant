import { useEffect, useState } from 'react';
import { CheckCircle2, ChevronRight, Clock, History, RotateCcw, XCircle } from 'lucide-react';
import {
  fetchAptitudeHistory,
  fetchAptitudeQuestions,
  fetchAptitudeStats,
  fetchAptitudeTopics,
  submitAptitudeAnswer,
} from '../api/aptitude';
import type {
  AptitudeAnswerResult,
  AptitudeHistoryItem,
  AptitudeQuestion,
  AptitudeStats,
} from '../api/aptitude';

type Tab = 'practice' | 'history';

const DIFFICULTIES = ['All', 'Easy', 'Medium', 'Hard'];

function diffBadge(level: string): string {
  if (level === 'Easy') return 'badge badge-easy';
  if (level === 'Hard') return 'badge badge-hard';
  return 'badge badge-medium';
}

export default function AptitudeModule() {
  const [tab, setTab] = useState<Tab>('practice');
  const [topics, setTopics] = useState<string[]>([]);
  const [topic, setTopic] = useState('All');
  const [difficulty, setDifficulty] = useState('All');

  const [questions, setQuestions] = useState<AptitudeQuestion[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [selected, setSelected] = useState<string | null>(null);
  const [result, setResult] = useState<AptitudeAnswerResult | null>(null);
  const [elapsed, setElapsed] = useState(0);
  const [submitting, setSubmitting] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [stats, setStats] = useState<AptitudeStats | null>(null);
  const [history, setHistory] = useState<AptitudeHistoryItem[]>([]);

  async function loadMeta() {
    try {
      const [t, s, h] = await Promise.all([
        fetchAptitudeTopics(),
        fetchAptitudeStats(),
        fetchAptitudeHistory(),
      ]);
      setTopics(t);
      setStats(s);
      setHistory(h);
    } catch {
      // handled in question fetch
    }
  }

  async function loadQuestions(t = topic, d = difficulty) {
    setLoading(true);
    setError('');
    try {
      const qs = await fetchAptitudeQuestions({ topic: t, difficulty: d, limit: 30 });
      setQuestions(qs);
      setCurrentIndex(0);
      setSelected(null);
      setResult(null);
      setElapsed(0);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load questions.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadMeta();
    loadQuestions('All', 'All');
  }, []);

  // Timer ticks while question is unanswered
  useEffect(() => {
    if (tab !== 'practice' || !questions[currentIndex] || result) return;
    const id = window.setInterval(() => setElapsed((s) => s + 1), 1000);
    return () => window.clearInterval(id);
  }, [tab, currentIndex, questions, result]);

  const currentQuestion = questions[currentIndex];

  async function handleSubmit() {
    if (!currentQuestion || !selected || result) return;
    setSubmitting(true);
    setError('');
    try {
      const res = await submitAptitudeAnswer({
        question_id: currentQuestion.id,
        selected_answer: selected,
        time_taken: elapsed,
      });
      setResult(res);
      const [s, h] = await Promise.all([fetchAptitudeStats(), fetchAptitudeHistory()]);
      setStats(s);
      setHistory(h);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not submit answer.');
    } finally {
      setSubmitting(false);
    }
  }

  function handleNext() {
    if (currentIndex + 1 < questions.length) {
      setCurrentIndex((i) => i + 1);
    } else {
      setCurrentIndex(0);
    }
    setSelected(null);
    setResult(null);
    setElapsed(0);
  }

  const options = currentQuestion
    ? [
        { key: 'A', label: currentQuestion.option_a },
        { key: 'B', label: currentQuestion.option_b },
        { key: 'C', label: currentQuestion.option_c },
        { key: 'D', label: currentQuestion.option_d },
      ]
    : [];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Aptitude Training</h1>
          <p>Sharpen speed and accuracy across Quantitative, Logical, and Verbal questions.</p>
        </div>
        <div className="tab-bar">
          <button
            type="button"
            className={`tab-btn ${tab === 'practice' ? 'active' : ''}`}
            onClick={() => setTab('practice')}
          >
            Practice Quiz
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
            <div className="stat-label">Attempted</div>
            <div className="stat-value">{stats.total_attempted}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Correct</div>
            <div className="stat-value" style={{ color: 'var(--success)' }}>
              {stats.total_correct}
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Accuracy</div>
            <div className="stat-value" style={{ color: 'var(--primary)' }}>
              {stats.accuracy}%
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Avg Time</div>
            <div className="stat-value">{stats.avg_time_seconds}s</div>
          </div>
        </div>
      )}

      {tab === 'practice' ? (
        <div>
          <div className="toolbar">
            <select
              className="select"
              style={{ width: 'auto', minWidth: 180 }}
              value={topic}
              onChange={(e) => {
                setTopic(e.target.value);
                loadQuestions(e.target.value, difficulty);
              }}
            >
              <option value="All">All Topics</option>
              {topics.map((t) => (
                <option key={t} value={t}>
                  {t}
                </option>
              ))}
            </select>

            <select
              className="select"
              style={{ width: 'auto', minWidth: 150 }}
              value={difficulty}
              onChange={(e) => {
                setDifficulty(e.target.value);
                loadQuestions(topic, e.target.value);
              }}
            >
              {DIFFICULTIES.map((d) => (
                <option key={d} value={d}>
                  {d === 'All' ? 'All Levels' : d}
                </option>
              ))}
            </select>

            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => loadQuestions(topic, difficulty)}
            >
              <RotateCcw size={14} /> Restart Set
            </button>
          </div>

          {error && <div className="alert alert-error">{error}</div>}

          {loading ? (
            <div className="card empty-state">
              <div className="spinner-dark" style={{ margin: '0 auto 12px' }} />
              Loading questions...
            </div>
          ) : !currentQuestion ? (
            <div className="card empty-state">
              No questions match your current filters. Try selecting &ldquo;All Topics&rdquo;.
            </div>
          ) : (
            <div className="card">
              <div className="flex-between mb-2">
                <div className="flex-row">
                  <span className="badge badge-primary">{currentQuestion.topic}</span>
                  <span className={diffBadge(currentQuestion.difficulty_level)}>
                    {currentQuestion.difficulty_level}
                  </span>
                  <span className="text-muted text-sm">
                    Question {currentIndex + 1} of {questions.length}
                  </span>
                </div>
                <span className="flex-row text-muted text-sm" style={{ fontWeight: 600 }}>
                  <Clock size={15} /> {elapsed}s
                </span>
              </div>

              <div className="progress-track mb-3">
                <div
                  className="progress-fill"
                  style={{ width: `${((currentIndex + 1) / questions.length) * 100}%` }}
                />
              </div>

              <h2 style={{ fontSize: '1.15rem', lineHeight: 1.55, fontWeight: 600 }}>
                {currentQuestion.question}
              </h2>

              <div className="option-list">
                {options.map((opt) => {
                  let cls = 'option-btn';
                  if (result) {
                    if (opt.key === result.correct_answer) cls += ' correct';
                    else if (opt.key === result.selected_answer && !result.is_correct)
                      cls += ' wrong';
                  } else if (selected === opt.key) {
                    cls += ' selected';
                  }
                  return (
                    <button
                      key={opt.key}
                      type="button"
                      className={cls}
                      disabled={Boolean(result)}
                      onClick={() => setSelected(opt.key)}
                    >
                      <span className="option-letter">{opt.key}</span>
                      <span>{opt.label}</span>
                    </button>
                  );
                })}
              </div>

              {result && (
                <div
                  className={`alert ${result.is_correct ? 'alert-success' : 'alert-error'}`}
                  style={{ flexDirection: 'column', gap: 6 }}
                >
                  <div className="flex-row" style={{ fontWeight: 700 }}>
                    {result.is_correct ? <CheckCircle2 size={18} /> : <XCircle size={18} />}
                    <span>
                      {result.is_correct
                        ? 'Correct!'
                        : `Incorrect — correct answer is ${result.correct_answer}.`}
                    </span>
                  </div>
                  {result.explanation && <div>{result.explanation}</div>}
                </div>
              )}

              <div className="flex-between mt-2">
                <span className="text-muted text-sm">
                  {result ? `Answered in ${result.time_taken ?? elapsed}s` : 'Select an option to check'}
                </span>
                {!result ? (
                  <button
                    type="button"
                    className="btn btn-primary"
                    disabled={!selected || submitting}
                    onClick={handleSubmit}
                  >
                    {submitting && <span className="spinner" />}
                    Check Answer
                  </button>
                ) : (
                  <button type="button" className="btn btn-primary" onClick={handleNext}>
                    {currentIndex + 1 < questions.length ? 'Next Question' : 'Loop Back'}
                    <ChevronRight size={16} />
                  </button>
                )}
              </div>
            </div>
          )}
        </div>
      ) : (
        <div className="card">
          <h3 className="card-title">Recent Attempts</h3>
          {history.length === 0 ? (
            <div className="empty-state">No aptitude attempts recorded yet.</div>
          ) : (
            <div className="activity-list">
              {history.map((item) => (
                <div key={item.id} className="activity-row">
                  <div style={{ minWidth: 0, flex: 1 }}>
                    <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>
                      {item.question.slice(0, 95)}
                      {item.question.length > 95 ? '...' : ''}
                    </div>
                    <div className="text-muted text-sm mt-1">
                      {item.topic} • {item.difficulty_level} • Selected {item.selected_answer} (Key:{' '}
                      {item.correct_answer}) {item.time_taken != null ? `• ${item.time_taken}s` : ''}
                    </div>
                  </div>
                  <span className={`badge ${item.is_correct ? 'badge-success' : 'badge-danger'}`}>
                    {item.is_correct ? 'Correct' : 'Wrong'}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
