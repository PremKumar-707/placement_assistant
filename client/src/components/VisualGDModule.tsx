import { useEffect, useState } from 'react';
import {
  ArrowRight,
  BarChart3,
  Bot,
  Clock,
  MessageSquareText,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  Users,
  Video,
} from 'lucide-react';
import { fetchVisualGDAnalytics } from '../api/visualGd';
import type { VisualGDAnalytics, VisualGDEvaluation } from '../api/visualGd';
import AIVirtualGDRoom from './AIVirtualGDRoom';
import HumanVideoGDRoom from './HumanVideoGDRoom';
import { VisualGDBarChart, VisualGDRadarChart, VisualGDTrendChart } from './VisualGDCharts';
import VisualGDReportView from './VisualGDReportView';

interface VisualGDModuleProps {
  studentId: number;
  studentName: string;
}

type StudioView = 'hub' | 'human' | 'virtual' | 'dashboard' | 'report';

function fmtTotalTime(sec: number): string {
  const m = Math.floor(sec / 60);
  const s = Math.round(sec % 60);
  return m > 0 ? `${m}m ${s}s` : `${s}s`;
}

export default function VisualGDModule({ studentId, studentName }: VisualGDModuleProps) {
  const [view, setView] = useState<StudioView>('hub');
  const [analytics, setAnalytics] = useState<VisualGDAnalytics | null>(null);
  const [loadingAnalytics, setLoadingAnalytics] = useState(true);
  const [activeReport, setActiveReport] = useState<VisualGDEvaluation | null>(null);

  async function loadAnalytics() {
    setLoadingAnalytics(true);
    try {
      const data = await fetchVisualGDAnalytics();
      setAnalytics(data);
    } catch {
      // handled gracefully with empty state
    } finally {
      setLoadingAnalytics(false);
    }
  }

  useEffect(() => {
    loadAnalytics();
  }, []);

  const avgMetrics = analytics
    ? [
        { label: 'Communication', value: analytics.category_averages.communication || 0, max: 20 },
        { label: 'Content', value: analytics.category_averages.content_quality || 0, max: 20 },
        { label: 'Fluency', value: analytics.category_averages.fluency || 0, max: 20 },
        { label: 'Logical', value: analytics.category_averages.logical_thinking || 0, max: 15 },
        { label: 'Participation', value: analytics.category_averages.team_participation || 0, max: 15 },
        { label: 'Listening', value: analytics.category_averages.listening_skills || 0, max: 10 },
      ]
    : [];

  return (
    <div className="vgd-studio">
      {/* Persistent Dark Studio Header (hidden only inside fullscreen meeting? keep clean top bar) */}
      <div className="vgd-studio-header">
        <div>
          <div className="vgd-chip-group" style={{ marginBottom: 6 }}>
            <span className="vgd-pill vgd-pill-mod">
              <Sparkles size={11} /> AI-Powered Real-Time Visual GD
            </span>
            <span className="vgd-pill">
              <ShieldCheck size={11} /> Transparent 100-Mark Rubric
            </span>
          </div>
          <h1>Visual Group Discussion Studio</h1>
          <p>
            Join live 4–8 participant WebRTC video rooms or practice against 5 photorealistic AI panelists with voice, lip-sync, and contextual memory.
          </p>
        </div>

        {(view === 'hub' || view === 'dashboard') && (
          <div className="vgd-mode-tabs">
            <button
              type="button"
              className={`vgd-mode-tab ${view === 'hub' ? 'active' : ''}`}
              onClick={() => setView('hub')}
            >
              <Video size={14} /> Discussion Modes
            </button>
            <button
              type="button"
              className={`vgd-mode-tab ${view === 'dashboard' ? 'active' : ''}`}
              onClick={() => {
                setView('dashboard');
                void loadAnalytics();
              }}
            >
              <BarChart3 size={14} /> Performance Dashboard
            </button>
          </div>
        )}
      </div>

      {/* HUB VIEW */}
      {view === 'hub' && (
        <div className="vgd-animate" style={{ display: 'grid', gap: 20 }}>
          <div className="vgd-two-col">
            {/* Mode 1 Card */}
            <div className="vgd-mode-card mode-human" onClick={() => setView('human')} role="button" tabIndex={0} onKeyDown={(e) => e.key === 'Enter' && setView('human')}>
              <div className="vgd-row-between">
                <span className="vgd-mode-icon blue">
                  <Users size={24} />
                </span>
                <span className="vgd-pill">Mode 1 • WebRTC</span>
              </div>
              <h2>Real Human Video GD</h2>
              <p>
                Host or join a Google Meet-style room with 4–8 peers using a 6-character code. Live camera/mic streaming, active-speaker detection, live captions, and individual post-GD AI evaluation reports.
              </p>
              <ul className="vgd-feature-list">
                <li>4–8 live video participants with WebRTC P2P</li>
                <li>Mute/unmute, camera toggle &amp; active speaker glow</li>
                <li>Shareable room code, timer &amp; live AI transcript</li>
                <li>Individual 100-mark AI reports after End GD</li>
              </ul>
              <span className="vgd-mode-cta">
                Launch Human Video Room <ArrowRight size={16} />
              </span>
            </div>

            {/* Mode 2 Card */}
            <div className="vgd-mode-card mode-virtual" onClick={() => setView('virtual')} role="button" tabIndex={0} onKeyDown={(e) => e.key === 'Enter' && setView('virtual')}>
              <div className="vgd-row-between">
                <span className="vgd-mode-icon purple">
                  <Bot size={24} />
                </span>
                <span className="vgd-pill vgd-pill-mod">Mode 2 • AI Panel</span>
              </div>
              <h2>Realistic AI Virtual GD</h2>
              <p>
                Step into an immersive virtual boardroom with 5 photorealistic human AI avatars—each with a unique voice, personality, lip-sync, natural head movement, and conversation memory.
              </p>
              <ul className="vgd-feature-list">
                <li>5 photorealistic avatars (Moderator + 4 panelists)</li>
                <li>Distinct voices, lip-sync &amp; 3D head motion</li>
                <li>Context-aware debate, follow-ups &amp; turn-taking</li>
                <li>Real-time speech recognition &amp; topic relevance</li>
              </ul>
              <span className="vgd-mode-cta">
                Start AI Virtual GD <ArrowRight size={16} />
              </span>
            </div>
          </div>

          {/* Transparent Rubric Strip */}
          <div className="vgd-panel">
            <div className="vgd-row-between" style={{ marginBottom: 12, flexWrap: 'wrap' }}>
              <h3 className="vgd-panel-title" style={{ margin: 0 }}>
                <ShieldCheck size={17} color="#34d399" /> Transparent 100-Mark AI Evaluation Rubric
              </h3>
              <span className="vgd-muted" style={{ fontSize: '0.8rem' }}>
                Transcript &amp; pacing only — zero facial scoring, zero invented scores
              </span>
            </div>
            <div className="vgd-rubric-chips">
              {[
                ['Communication Skills', '20 pts'],
                ['Content Quality', '20 pts'],
                ['Fluency', '20 pts'],
                ['Logical Thinking', '15 pts'],
                ['Team Participation', '15 pts'],
                ['Listening Skills', '10 pts'],
              ].map(([label, pts]) => (
                <div key={label} className="vgd-rubric-chip">
                  <span>{label}</span>
                  <strong>{pts}</strong>
                </div>
              ))}
            </div>
          </div>

          {/* Quick Preview of User Stats */}
          {analytics && analytics.total_evaluations > 0 && (
            <div className="vgd-panel vgd-row-between" style={{ flexWrap: 'wrap', gap: 14 }}>
              <div style={{ display: 'flex', gap: 28, flexWrap: 'wrap' }}>
                <div>
                  <div className="vgd-kpi-label">Evaluations</div>
                  <div className="vgd-kpi-val">{analytics.total_evaluations}</div>
                </div>
                <div>
                  <div className="vgd-kpi-label">Avg Score</div>
                  <div className="vgd-kpi-val" style={{ color: '#818cf8' }}>
                    {analytics.evaluated_with_speech > 0 ? `${analytics.avg_overall}/100` : '—'}
                  </div>
                </div>
                <div>
                  <div className="vgd-kpi-label">Total Speaking</div>
                  <div className="vgd-kpi-val" style={{ color: '#34d399' }}>
                    {fmtTotalTime(analytics.total_speaking_seconds)}
                  </div>
                </div>
              </div>
              <button type="button" className="vgd-btn vgd-btn-ghost" onClick={() => setView('dashboard')}>
                Open Full Dashboard <ArrowRight size={15} />
              </button>
            </div>
          )}
        </div>
      )}

      {/* MODE 1: HUMAN VIDEO GD */}
      {view === 'human' && (
        <HumanVideoGDRoom
          studentId={studentId}
          studentName={studentName}
          onBack={() => setView('hub')}
          onEvaluationSaved={loadAnalytics}
        />
      )}

      {/* MODE 2: AI VIRTUAL GD */}
      {view === 'virtual' && (
        <AIVirtualGDRoom
          studentName={studentName}
          onBack={() => setView('hub')}
          onEvaluationSaved={loadAnalytics}
        />
      )}

      {/* SINGLE REPORT DETAIL */}
      {view === 'report' && activeReport && (
        <VisualGDReportView
          evaluation={activeReport}
          onBack={() => setView('dashboard')}
          backLabel="Back to Performance Dashboard"
        />
      )}

      {/* PERFORMANCE DASHBOARD */}
      {view === 'dashboard' && (
        <div className="vgd-animate" style={{ display: 'grid', gap: 18 }}>
          <div className="vgd-row-between">
            <h2 style={{ fontSize: '1.15rem', margin: 0 }}>Your Visual GD Performance Dashboard</h2>
            <button type="button" className="vgd-btn vgd-btn-ghost" onClick={loadAnalytics}>
              <RefreshCw size={14} /> Refresh
            </button>
          </div>

          {loadingAnalytics && !analytics ? (
            <div className="vgd-panel vgd-empty-box">Loading analytics...</div>
          ) : !analytics ? (
            <div className="vgd-panel vgd-empty-box">Unable to load analytics right now.</div>
          ) : (
            <>
              <div className="vgd-kpi-grid">
                <div className="vgd-kpi-card">
                  <span className="vgd-kpi-label"><TrendingUp size={13} /> Avg Overall Score</span>
                  <strong className="vgd-kpi-val" style={{ color: '#818cf8' }}>
                    {analytics.evaluated_with_speech > 0 ? `${analytics.avg_overall}/100` : '—'}
                  </strong>
                </div>
                <div className="vgd-kpi-card">
                  <span className="vgd-kpi-label"><Sparkles size={13} /> Best Score</span>
                  <strong className="vgd-kpi-val" style={{ color: '#34d399' }}>
                    {analytics.evaluated_with_speech > 0 ? `${analytics.best_overall}/100` : '—'}
                  </strong>
                </div>
                <div className="vgd-kpi-card">
                  <span className="vgd-kpi-label"><Clock size={13} /> Speaking Duration</span>
                  <strong className="vgd-kpi-val">{fmtTotalTime(analytics.total_speaking_seconds)}</strong>
                </div>
                <div className="vgd-kpi-card">
                  <span className="vgd-kpi-label"><MessageSquareText size={13} /> Contributions</span>
                  <strong className="vgd-kpi-val">{analytics.total_contributions}</strong>
                </div>
              </div>

              <div className="vgd-two-col">
                <div className="vgd-panel">
                  <h3 className="vgd-panel-title">Average Skill Radar</h3>
                  <div style={{ display: 'flex', justifyContent: 'center' }}>
                    <VisualGDRadarChart metrics={avgMetrics} />
                  </div>
                </div>
                <div className="vgd-panel">
                  <h3 className="vgd-panel-title">Average Category Breakdown</h3>
                  <VisualGDBarChart metrics={avgMetrics} />
                </div>
              </div>

              <div className="vgd-panel">
                <h3 className="vgd-panel-title">Score Progression History</h3>
                <VisualGDTrendChart points={analytics.trend} />
              </div>

              <div className="vgd-panel">
                <h3 className="vgd-panel-title">Past Evaluation Reports ({analytics.recent_evaluations.length})</h3>
                {analytics.recent_evaluations.length === 0 ? (
                  <div className="vgd-empty-box">
                    No Visual GD reports yet. Launch either Mode 1 or Mode 2 to record your first session!
                  </div>
                ) : (
                  <div style={{ display: 'grid', gap: 10 }}>
                    {analytics.recent_evaluations.map((ev) => (
                      <button
                        key={ev.id}
                        type="button"
                        className="vgd-history-item"
                        onClick={() => {
                          setActiveReport(ev);
                          setView('report');
                        }}
                      >
                        <div style={{ flex: 1, minWidth: 0, textAlign: 'left' }}>
                          <div style={{ fontWeight: 700, color: '#f8fafc', fontSize: '0.94rem' }}>
                            {ev.topic_title}
                          </div>
                          <div className="vgd-muted" style={{ fontSize: '0.8rem', marginTop: 2 }}>
                            {ev.mode === 'ai_virtual' ? 'AI Virtual GD' : 'Real Human Video GD'} •{' '}
                            {ev.contribution_count} turns • {fmtTotalTime(ev.speaking_duration_seconds)}
                          </div>
                        </div>
                        <span className="vgd-pill vgd-pill-mod" style={{ fontSize: '0.86rem' }}>
                          {ev.has_speech_data && ev.overall_score !== null ? `${ev.overall_score}/100` : 'No Speech'}
                        </span>
                      </button>
                    ))}
                  </div>
                )}
              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
}
