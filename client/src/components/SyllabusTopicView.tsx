import { useEffect, useState } from 'react';
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Circle,
  Clock,
  HelpCircle,
  Lightbulb,
  RotateCcw,
  Sparkles,
  Target,
  XCircle,
} from 'lucide-react';
import {
  fetchSyllabusTopic,
  setTopicCompleted,
  submitSyllabusPractice,
} from '../api/syllabus';
import type {
  SyllabusPracticeResult,
  SyllabusTopicDetail,
  SyllabusTopicSummary,
} from '../api/syllabus';

interface SyllabusTopicViewProps {
  slug: string;
  allTopics: SyllabusTopicSummary[];
  onBack: () => void;
  onNavigateTopic: (slug: string) => void;
  onProgressChanged: () => void;
}

type DetailTab = 'study' | 'practice';

function diffBadge(level: string): string {
  if (level === 'Easy') return 'badge badge-easy';
  if (level === 'Hard') return 'badge badge-hard';
  return 'badge badge-medium';
}

export default function SyllabusTopicView({
  slug,
  allTopics,
  onBack,
  onNavigateTopic,
  onProgressChanged,
}: SyllabusTopicViewProps) {
  const [topic, setTopic] = useState<SyllabusTopicDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [tab, setTab] = useState<DetailTab>('study');
  const [toggling, setToggling] = useState(false);

  // Study guide example expand states
  const [openExamples, setOpenExamples] = useState<Record<number, boolean>>({ 0: true });

  // MCQ practice states (keyed by question.id)
  const [selectedMap, setSelectedMap] = useState<Record<number, string>>({});
  const [resultMap, setResultMap] = useState<Record<number, SyllabusPracticeResult>>({});
  const [submittingId, setSubmittingId] = useState<number | null>(null);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError('');
    setTab('study');
    setSelectedMap({});
    setResultMap({});
    setOpenExamples({ 0: true });

    fetchSyllabusTopic(slug)
      .then((data) => {
        if (active) setTopic(data);
      })
      .catch((err) => {
        if (active) {
          setError(err instanceof Error ? err.message : 'Failed to load topic.');
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [slug]);

  const currentIdx = allTopics.findIndex((t) => t.slug === slug);
  const prevTopic = currentIdx > 0 ? allTopics[currentIdx - 1] : null;
  const nextTopic = currentIdx >= 0 && currentIdx < allTopics.length - 1 ? allTopics[currentIdx + 1] : null;

  async function handleToggleComplete() {
    if (!topic || toggling) return;
    setToggling(true);
    setError('');
    try {
      const updated = await setTopicCompleted(topic.slug, !topic.is_completed);
      setTopic((prev) =>
        prev
          ? {
              ...prev,
              is_completed: updated.is_completed,
              completed_at: updated.completed_at,
              status: updated.status,
            }
          : prev
      );
      onProgressChanged();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not update completion status.');
    } finally {
      setToggling(false);
    }
  }

  async function handleCheckAnswer(questionId: number) {
    if (!topic) return;
    const selected = selectedMap[questionId];
    if (!selected || submittingId !== null) return;
    setSubmittingId(questionId);
    setError('');
    try {
      const res = await submitSyllabusPractice(topic.slug, {
        question_id: questionId,
        selected_answer: selected,
      });
      setResultMap((prev) => ({ ...prev, [questionId]: res }));
      setTopic((prev) =>
        prev
          ? {
              ...prev,
              mcqs_attempted: res.mcqs_attempted,
              mcqs_correct: res.mcqs_correct,
              accuracy: res.accuracy,
              status: res.status,
            }
          : prev
      );
      onProgressChanged();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to submit answer.');
    } finally {
      setSubmittingId(null);
    }
  }

  function handleRetryQuestion(questionId: number) {
    setSelectedMap((prev) => {
      const next = { ...prev };
      delete next[questionId];
      return next;
    });
    setResultMap((prev) => {
      const next = { ...prev };
      delete next[questionId];
      return next;
    });
  }

  function handleResetPracticeSession() {
    setSelectedMap({});
    setResultMap({});
  }

  if (loading) {
    return (
      <div className="card empty-state">
        <div className="spinner-dark" style={{ margin: '0 auto 12px' }} />
        Loading study guide &amp; practice MCQs...
      </div>
    );
  }

  if (!topic) {
    return (
      <div className="card">
        <div className="alert alert-error">{error || 'Topic not found.'}</div>
        <button type="button" className="btn btn-secondary" onClick={onBack}>
          <ArrowLeft size={16} /> Back to Syllabus
        </button>
      </div>
    );
  }

  const answeredInSession = Object.keys(resultMap).length;
  const correctInSession = Object.values(resultMap).filter((r) => r.is_correct).length;
  const sessionPct =
    topic.questions.length > 0 ? Math.round((answeredInSession / topic.questions.length) * 100) : 0;

  return (
    <div className="syl-animate">
      {/* Top breadcrumb + navigation */}
      <div className="flex-between mb-2" style={{ flexWrap: 'wrap' }}>
        <button type="button" className="btn btn-secondary btn-sm" onClick={onBack}>
          <ArrowLeft size={15} /> Back to Syllabus
        </button>

        <div className="flex-row">
          {prevTopic && (
            <button
              type="button"
              className="btn btn-ghost btn-sm"
              onClick={() => onNavigateTopic(prevTopic.slug)}
            >
              <ArrowLeft size={14} /> {prevTopic.title}
            </button>
          )}
          {nextTopic && (
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => onNavigateTopic(nextTopic.slug)}
            >
              {nextTopic.title} <ArrowRight size={14} />
            </button>
          )}
        </div>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      {/* Topic header card */}
      <div className="syl-detail-hero">
        <div className="flex-between" style={{ alignItems: 'flex-start', flexWrap: 'wrap', gap: 16 }}>
          <div style={{ flex: '1 1 380px' }}>
            <div className="flex-row mb-2">
              <span className="badge badge-primary">{topic.category}</span>
              <span className={diffBadge(topic.difficulty_level)}>{topic.difficulty_level}</span>
              <span className="badge badge-neutral">
                <Clock size={12} /> {topic.estimated_minutes} min
              </span>
              <span className="badge badge-neutral">
                <HelpCircle size={12} /> {topic.questions.length} MCQs
              </span>
            </div>
            <h1 style={{ fontSize: '1.65rem', fontWeight: 800, letterSpacing: '-0.02em' }}>
              {topic.title}
            </h1>
            <p className="text-muted mt-1" style={{ maxWidth: 680 }}>
              {topic.description}
            </p>
          </div>

          <button
            type="button"
            className={`btn ${topic.is_completed ? 'btn-success' : 'btn-primary'}`}
            disabled={toggling}
            onClick={handleToggleComplete}
            style={{ minWidth: 190 }}
          >
            {toggling ? (
              <span className="spinner" />
            ) : topic.is_completed ? (
              <CheckCircle2 size={17} />
            ) : (
              <Circle size={17} />
            )}
            {topic.is_completed ? 'Completed' : 'Mark as Completed'}
          </button>
        </div>

        {/* Mini progress summary strip */}
        <div
          className="flex-between mt-3"
          style={{
            paddingTop: 16,
            borderTop: '1px solid var(--border)',
            flexWrap: 'wrap',
            gap: 14,
          }}
        >
          <div className="tab-bar">
            <button
              type="button"
              className={`tab-btn ${tab === 'study' ? 'active' : ''}`}
              onClick={() => setTab('study')}
            >
              <BookOpen size={14} style={{ verticalAlign: '-2px', marginRight: 6 }} />
              Study Guide
            </button>
            <button
              type="button"
              className={`tab-btn ${tab === 'practice' ? 'active' : ''}`}
              onClick={() => setTab('practice')}
            >
              <Target size={14} style={{ verticalAlign: '-2px', marginRight: 6 }} />
              Practice MCQs ({topic.questions.length})
            </button>
          </div>

          <div className="flex-row text-sm" style={{ gap: 16 }}>
            <span className="text-muted">
              Attempts: <strong style={{ color: 'var(--text)' }}>{topic.mcqs_attempted}</strong>
            </span>
            <span className="text-muted">
              Accuracy:{' '}
              <strong style={{ color: topic.accuracy >= 70 ? 'var(--success)' : 'var(--primary)' }}>
                {topic.accuracy}%
              </strong>
            </span>
            <span
              className={`badge ${
                topic.is_completed
                  ? 'badge-success'
                  : topic.mcqs_attempted > 0
                  ? 'badge-primary'
                  : 'badge-neutral'
              }`}
            >
              {topic.is_completed
                ? 'Completed'
                : topic.mcqs_attempted > 0
                ? 'In Progress'
                : 'Not Started'}
            </span>
          </div>
        </div>
      </div>

      {/* Tab Content */}
      {tab === 'study' ? (
        <div style={{ display: 'grid', gap: 18 }}>
          {/* Overview */}
          <div className="card">
            <h3 className="card-title">
              <BookOpen size={18} color="#4f46e5" /> Topic Overview
            </h3>
            <p style={{ lineHeight: 1.7, color: '#334155', fontSize: '0.96rem' }}>
              {topic.overview}
            </p>
          </div>

          {/* Key Concepts + Formulas */}
          <div className="grid-2">
            <div className="card">
              <h3 className="card-title">
                <Sparkles size={18} color="#059669" /> Key Concepts
              </h3>
              <div style={{ display: 'grid', gap: 9 }}>
                {topic.key_concepts.map((concept, idx) => (
                  <div key={idx} className="syl-concept-item">
                    <span
                      style={{
                        width: 22,
                        height: 22,
                        borderRadius: 6,
                        background: 'var(--primary-soft)',
                        color: 'var(--primary)',
                        fontWeight: 700,
                        fontSize: '0.76rem',
                        display: 'inline-flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        flexShrink: 0,
                      }}
                    >
                      {idx + 1}
                    </span>
                    <span>{concept}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="card">
              <h3 className="card-title">
                <Target size={18} color="#4f46e5" /> Formulas, Rules &amp; Shortcuts
              </h3>
              <div style={{ display: 'grid', gap: 10 }}>
                {topic.formulas.map((f, idx) => (
                  <div key={idx} className="syl-formula-card">
                    <div style={{ fontWeight: 700, fontSize: '0.88rem' }}>{f.label}</div>
                    <div className="syl-formula-expr">{f.expression}</div>
                    {f.note && <div className="text-muted text-sm">{f.note}</div>}
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Worked Examples */}
          <div className="card">
            <h3 className="card-title">
              <CheckCircle2 size={18} color="#0284c7" /> Worked Examples (Step-by-Step)
            </h3>
            <div style={{ display: 'grid', gap: 12 }}>
              {topic.worked_examples.map((ex, idx) => {
                const isOpen = Boolean(openExamples[idx]);
                return (
                  <div key={idx} className="syl-example-card">
                    <button
                      type="button"
                      className="syl-example-header"
                      onClick={() =>
                        setOpenExamples((prev) => ({ ...prev, [idx]: !prev[idx] }))
                      }
                    >
                      <span>
                        Example {idx + 1}: {ex.problem}
                      </span>
                      {isOpen ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
                    </button>
                    {isOpen && (
                      <div className="syl-example-body">
                        {ex.steps.map((step, sIdx) => (
                          <div key={sIdx} className="flex-row" style={{ alignItems: 'flex-start' }}>
                            <span
                              className="badge badge-neutral"
                              style={{ minWidth: 56, justifyContent: 'center' }}
                            >
                              Step {sIdx + 1}
                            </span>
                            <span style={{ flex: 1, fontSize: '0.9rem', color: '#334155' }}>
                              {step}
                            </span>
                          </div>
                        ))}
                        <div className="alert alert-success mt-1" style={{ marginBottom: 0 }}>
                          <strong>Answer:</strong> {ex.answer}
                        </div>
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>

          {/* Exam Tips */}
          {topic.tips.length > 0 && (
            <div className="card">
              <h3 className="card-title">
                <Lightbulb size={18} color="#d97706" /> Placement Exam Tips
              </h3>
              <div style={{ display: 'grid', gap: 9 }}>
                {topic.tips.map((tip, idx) => (
                  <div key={idx} className="syl-tip-item">
                    <Lightbulb size={16} style={{ flexShrink: 0, marginTop: 2 }} />
                    <span>{tip}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Call to action to start practice */}
          <div
            className="card flex-between"
            style={{
              background: 'linear-gradient(135deg, #eef2ff 0%, #f0fdf9 100%)',
              borderColor: '#c7d2fe',
              flexWrap: 'wrap',
              gap: 14,
            }}
          >
            <div>
              <h3 style={{ fontWeight: 800, fontSize: '1.05rem' }}>
                Ready to test your understanding?
              </h3>
              <p className="text-muted text-sm">
                Solve {topic.questions.length} curated MCQs with instant explanations and progress tracking.
              </p>
            </div>
            <button type="button" className="btn btn-primary" onClick={() => setTab('practice')}>
              Start Practice MCQs <ArrowRight size={16} />
            </button>
          </div>
        </div>
      ) : (
        <div style={{ display: 'grid', gap: 16 }}>
          {/* Practice session progress bar */}
          <div className="card">
            <div className="flex-between mb-2" style={{ flexWrap: 'wrap' }}>
              <div>
                <div style={{ fontWeight: 700, fontSize: '0.96rem' }}>
                  Session Progress: {answeredInSession} / {topic.questions.length} answered
                </div>
                <div className="text-muted text-sm">
                  {answeredInSession > 0
                    ? `${correctInSession} correct in this session (${Math.round(
                        (correctInSession / answeredInSession) * 100
                      )}% accuracy)`
                    : 'Choose an option for each question and click Check Answer to see the explanation.'}
                </div>
              </div>
              {answeredInSession > 0 && (
                <button
                  type="button"
                  className="btn btn-secondary btn-sm"
                  onClick={handleResetPracticeSession}
                >
                  <RotateCcw size={14} /> Reset Session
                </button>
              )}
            </div>
            <div className="progress-track">
              <div
                className="progress-fill"
                style={{ width: `${sessionPct}%`, background: 'var(--success)' }}
              />
            </div>
          </div>

          {topic.questions.length === 0 ? (
            <div className="card empty-state">No MCQs available for this topic yet.</div>
          ) : (
            topic.questions.map((q, idx) => {
              const selected = selectedMap[q.id];
              const res = resultMap[q.id];
              const options = [
                { key: 'A', label: q.option_a },
                { key: 'B', label: q.option_b },
                { key: 'C', label: q.option_c },
                { key: 'D', label: q.option_d },
              ];
              return (
                <div
                  key={q.id}
                  className={`syl-mcq-card ${
                    res ? (res.is_correct ? 'is-correct' : 'is-wrong') : ''
                  }`}
                >
                  <div className="flex-between mb-2">
                    <span className="badge badge-neutral">Question {idx + 1}</span>
                    <span className={diffBadge(q.difficulty_level)}>{q.difficulty_level}</span>
                  </div>

                  <p
                    style={{
                      fontWeight: 600,
                      fontSize: '1rem',
                      lineHeight: 1.55,
                      whiteSpace: 'pre-line',
                    }}
                  >
                    {q.question}
                  </p>

                  <div className="option-list">
                    {options.map((opt) => {
                      let cls = 'option-btn';
                      if (res) {
                        if (opt.key === res.correct_answer) cls += ' correct';
                        else if (opt.key === res.selected_answer && !res.is_correct)
                          cls += ' wrong';
                      } else if (selected === opt.key) {
                        cls += ' selected';
                      }
                      return (
                        <button
                          key={opt.key}
                          type="button"
                          className={cls}
                          disabled={Boolean(res)}
                          onClick={() =>
                            setSelectedMap((prev) => ({ ...prev, [q.id]: opt.key }))
                          }
                        >
                          <span className="option-letter">{opt.key}</span>
                          <span>{opt.label}</span>
                        </button>
                      );
                    })}
                  </div>

                  {res && (
                    <div
                      className={`alert ${res.is_correct ? 'alert-success' : 'alert-error'}`}
                      style={{ flexDirection: 'column', gap: 6, marginBottom: 12 }}
                    >
                      <div className="flex-row" style={{ fontWeight: 700 }}>
                        {res.is_correct ? <CheckCircle2 size={17} /> : <XCircle size={17} />}
                        <span>
                          {res.is_correct
                            ? 'Correct Answer!'
                            : `Incorrect — Correct Answer is ${res.correct_answer}.`}
                        </span>
                      </div>
                      {res.explanation && (
                        <div style={{ lineHeight: 1.55 }}>{res.explanation}</div>
                      )}
                    </div>
                  )}

                  <div className="flex-between">
                    <span className="text-muted text-sm">
                      {res ? 'Recorded in your syllabus progress' : 'Select an option to check'}
                    </span>
                    {!res ? (
                      <button
                        type="button"
                        className="btn btn-primary btn-sm"
                        disabled={!selected || submittingId === q.id}
                        onClick={() => handleCheckAnswer(q.id)}
                      >
                        {submittingId === q.id && <span className="spinner" />}
                        Check Answer
                      </button>
                    ) : (
                      <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        onClick={() => handleRetryQuestion(q.id)}
                      >
                        <RotateCcw size={13} /> Try Again
                      </button>
                    )}
                  </div>
                </div>
              );
            })
          )}

          {/* Bottom completion prompt */}
          {!topic.is_completed && answeredInSession === topic.questions.length && topic.questions.length > 0 && (
            <div
              className="card flex-between"
              style={{ background: 'var(--success-soft)', borderColor: '#6ee7b7', flexWrap: 'wrap', gap: 12 }}
            >
              <div>
                <div style={{ fontWeight: 800, color: '#065f46' }}>
                  You finished all practice MCQs for {topic.title}!
                </div>
                <div className="text-sm" style={{ color: '#047857' }}>
                  Score: {correctInSession}/{topic.questions.length}. Mark this topic completed to update your overall syllabus bar.
                </div>
              </div>
              <button
                type="button"
                className="btn btn-success"
                disabled={toggling}
                onClick={handleToggleComplete}
              >
                <CheckCircle2 size={16} /> Mark as Completed
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
