import { useEffect, useState } from 'react';
import type { KeyboardEvent } from 'react';
import {
  CheckCircle2,
  Cpu,
  History,
  Lightbulb,
  Play,
  RotateCcw,
  Send,
  Timer,
  XCircle,
} from 'lucide-react';
import {
  fetchProgrammingHistory,
  fetchProgrammingQuestions,
  fetchProgrammingStats,
  runCode,
  submitCode,
} from '../api/programming';
import type { CodingResult, ProgrammingQuestion, ProgrammingStats } from '../api/programming';

export default function ProgrammingModule() {
  const [tab, setTab] = useState<'lab' | 'history'>('lab');
  const [difficulty, setDifficulty] = useState('All');
  const [questions, setQuestions] = useState<ProgrammingQuestion[]>([]);
  const [selected, setSelected] = useState<ProgrammingQuestion | null>(null);
  const [code, setCode] = useState('');
  const [showHints, setShowHints] = useState(false);

  const [result, setResult] = useState<CodingResult | null>(null);
  const [stats, setStats] = useState<ProgrammingStats | null>(null);
  const [history, setHistory] = useState<CodingResult[]>([]);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState('');

  async function loadAll(diff = difficulty) {
    setLoading(true);
    setError('');
    try {
      const [qs, s, h] = await Promise.all([
        fetchProgrammingQuestions(diff),
        fetchProgrammingStats(),
        fetchProgrammingHistory(),
      ]);
      setQuestions(qs);
      setStats(s);
      setHistory(h);
      if (qs.length > 0) {
        setSelected(qs[0]);
        setCode(qs[0].starter_code);
      } else {
        setSelected(null);
        setCode('');
      }
      setResult(null);
      setShowHints(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load programming challenges.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadAll('All');
  }, []);

  function pickQuestion(q: ProgrammingQuestion) {
    setSelected(q);
    setCode(q.starter_code);
    setResult(null);
    setShowHints(false);
    setError('');
  }

  function handleEditorKeyDown(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === 'Tab') {
      e.preventDefault();
      const target = e.currentTarget;
      const start = target.selectionStart;
      const end = target.selectionEnd;
      const updated = code.slice(0, start) + '    ' + code.slice(end);
      setCode(updated);
      requestAnimationFrame(() => {
        target.selectionStart = target.selectionEnd = start + 4;
      });
    }
  }

  async function execute(mode: 'run' | 'submit') {
    if (!selected) return;
    setRunning(true);
    setError('');
    try {
      const res =
        mode === 'run'
          ? await runCode({ question_id: selected.id, code })
          : await submitCode({ question_id: selected.id, code });
      setResult(res);
      if (mode === 'submit') {
        const [s, h] = await Promise.all([fetchProgrammingStats(), fetchProgrammingHistory()]);
        setStats(s);
        setHistory(h);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Execution failed.');
    } finally {
      setRunning(false);
    }
  }

  const solvedSet = new Set(stats?.solved_ids || []);

  if (loading) {
    return (
      <div className="empty-state">
        <div className="spinner-dark" style={{ margin: '0 auto 12px' }} />
        Loading coding lab...
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Programming Lab</h1>
          <p>Write Python solutions and validate them against automated test suites.</p>
        </div>
        <div className="tab-bar">
          <button
            type="button"
            className={`tab-btn ${tab === 'lab' ? 'active' : ''}`}
            onClick={() => setTab('lab')}
          >
            Code Sandbox
          </button>
          <button
            type="button"
            className={`tab-btn ${tab === 'history' ? 'active' : ''}`}
            onClick={() => setTab('history')}
          >
            <History size={14} style={{ verticalAlign: '-2px', marginRight: 5 }} />
            Submissions ({history.length})
          </button>
        </div>
      </div>

      {stats && (
        <div className="grid-3 mb-3">
          <div className="stat-card">
            <div className="stat-label">Problems Solved</div>
            <div className="stat-value" style={{ color: 'var(--success)' }}>
              {stats.solved_count}/{stats.total_questions}
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Total Submissions</div>
            <div className="stat-value">{stats.total_submissions}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Pass Rate</div>
            <div className="stat-value" style={{ color: 'var(--primary)' }}>
              {stats.pass_rate}%
            </div>
          </div>
        </div>
      )}

      {error && <div className="alert alert-error">{error}</div>}

      {tab === 'lab' ? (
        <div style={{ display: 'grid', gridTemplateColumns: '290px 1fr', gap: 18, alignItems: 'start' }}>
          <div className="card">
            <div className="flex-between mb-2">
              <h3 className="card-title" style={{ margin: 0 }}>
                Challenges
              </h3>
              <select
                className="select"
                style={{ width: 'auto', padding: '5px 9px', fontSize: '0.8rem' }}
                value={difficulty}
                onChange={(e) => {
                  setDifficulty(e.target.value);
                  loadAll(e.target.value);
                }}
              >
                <option value="All">All</option>
                <option value="Easy">Easy</option>
                <option value="Medium">Medium</option>
                <option value="Hard">Hard</option>
              </select>
            </div>
            <div className="selectable-list">
              {questions.map((q) => {
                const isSolved = solvedSet.has(q.id);
                return (
                  <button
                    key={q.id}
                    type="button"
                    className={`selectable-item ${selected?.id === q.id ? 'active' : ''}`}
                    onClick={() => pickQuestion(q)}
                  >
                    <div className="flex-between">
                      <span style={{ fontWeight: 700, fontSize: '0.9rem' }}>{q.title}</span>
                      {isSolved && <CheckCircle2 size={15} color="#059669" />}
                    </div>
                    <div className="flex-row mt-1">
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
                      <span className="text-muted mono">{q.function_name}()</span>
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

          <div style={{ display: 'grid', gap: 16 }}>
            {selected && (
              <>
                <div className="card">
                  <div className="flex-between mb-2">
                    <div className="flex-row">
                      <h2 style={{ fontSize: '1.2rem', fontWeight: 800 }}>{selected.title}</h2>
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
                    <span className="badge badge-neutral mono">Python 3</span>
                  </div>

                  <p style={{ whiteSpace: 'pre-line', color: '#334155', fontSize: '0.93rem' }}>
                    {selected.problem_statement}
                  </p>

                  {selected.hints.length > 0 && (
                    <div className="mt-2">
                      <button
                        type="button"
                        className="btn btn-ghost btn-sm"
                        onClick={() => setShowHints((v) => !v)}
                      >
                        <Lightbulb size={14} color="#d97706" />
                        {showHints ? 'Hide Hints' : `Show Hints (${selected.hints.length})`}
                      </button>
                      {showHints && (
                        <div className="alert alert-info mt-1" style={{ flexDirection: 'column' }}>
                          {selected.hints.map((h, i) => (
                            <div key={i}>
                              <strong>Hint {i + 1}:</strong> {h}
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  )}

                  <div className="mt-3">
                    <div className="flex-between mb-2">
                      <label style={{ fontWeight: 700, fontSize: '0.86rem' }}>
                        Solution Editor ({selected.function_name})
                      </label>
                      <button
                        type="button"
                        className="btn btn-ghost btn-sm"
                        onClick={() => setCode(selected.starter_code)}
                      >
                        <RotateCcw size={13} /> Reset Code
                      </button>
                    </div>
                    <textarea
                      className="code-editor"
                      value={code}
                      onChange={(e) => setCode(e.target.value)}
                      onKeyDown={handleEditorKeyDown}
                      spellCheck={false}
                    />
                  </div>

                  <div className="flex-between mt-3">
                    <span className="text-muted text-sm">
                      Runs in an isolated Python subprocess with a 3s timeout.
                    </span>
                    <div className="flex-row">
                      <button
                        type="button"
                        className="btn btn-secondary"
                        disabled={running}
                        onClick={() => execute('run')}
                      >
                        {running ? <span className="spinner-dark" style={{ width: 14, height: 14 }} /> : <Play size={14} />}
                        Run Tests
                      </button>
                      <button
                        type="button"
                        className="btn btn-success"
                        disabled={running}
                        onClick={() => execute('submit')}
                      >
                        <Send size={14} /> Submit Solution
                      </button>
                    </div>
                  </div>
                </div>

                {result && (
                  <div className="card">
                    <div className="flex-between mb-3">
                      <div className="flex-row">
                        {result.passed ? (
                          <CheckCircle2 size={20} color="#059669" />
                        ) : (
                          <XCircle size={20} color="#dc2626" />
                        )}
                        <h3 style={{ fontSize: '1.05rem', fontWeight: 700 }}>
                          {result.passed
                            ? 'All Test Cases Passed!'
                            : `${result.passed_count}/${result.total_count} Test Cases Passed`}
                        </h3>
                      </div>
                      <div className="flex-row text-muted text-sm">
                        <span className="flex-row" style={{ gap: 4 }}>
                          <Timer size={14} /> {result.execution_time} ms
                        </span>
                        <span className="flex-row" style={{ gap: 4 }}>
                          <Cpu size={14} /> {result.memory_usage} KB
                        </span>
                      </div>
                    </div>

                    {result.error_message && (
                      <div className="alert alert-error mono">{result.error_message}</div>
                    )}

                    <div style={{ display: 'grid', gap: 10 }}>
                      {result.test_results.map((tc, i) => (
                        <div key={i} className={`test-case-card ${tc.passed ? 'pass' : 'fail'}`}>
                          <div className="flex-between mb-2">
                            <strong>{tc.label}</strong>
                            <span className={`badge ${tc.passed ? 'badge-success' : 'badge-danger'}`}>
                              {tc.passed ? 'PASS' : 'FAIL'}
                            </span>
                          </div>
                          <div className="mono">
                            <div>Input: {JSON.stringify(tc.input)}</div>
                            <div>Expected: {JSON.stringify(tc.expected)}</div>
                            <div>Actual: {tc.error ? tc.error : JSON.stringify(tc.actual)}</div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      ) : (
        <div className="card">
          <h3 className="card-title">Submission History</h3>
          {history.length === 0 ? (
            <div className="empty-state">No code submissions yet.</div>
          ) : (
            <div className="activity-list">
              {history.map((item, idx) => (
                <div key={item.id ?? idx} className="activity-row">
                  <div>
                    <div style={{ fontWeight: 700, fontSize: '0.92rem' }}>{item.question_title}</div>
                    <div className="text-muted text-sm">
                      {item.passed_count}/{item.total_count} passed • {item.execution_time} ms •{' '}
                      {item.memory_usage} KB
                    </div>
                  </div>
                  <span className={`badge ${item.passed ? 'badge-success' : 'badge-danger'}`}>
                    {item.passed ? 'Accepted' : 'Failed'}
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
