import { useEffect, useState } from 'react';
import {
  ArrowRight,
  Brain,
  Clock,
  Code2,
  Lightbulb,
  MessageSquare,
  RefreshCw,
  UserCheck,
} from 'lucide-react';
import { fetchDashboard } from '../api/auth';
import type { DashboardData, ModuleSummary } from '../api/auth';
import type { ModuleKey } from '../pages/DashboardPage';

interface DashboardProps {
  onNavigate: (module: ModuleKey) => void;
}

const MODULE_META: Record<
  ModuleSummary['key'],
  { icon: typeof Brain; bg: string; color: string; desc: string }
> = {
  aptitude: {
    icon: Brain,
    bg: '#eef2ff',
    color: '#4f46e5',
    desc: 'Quantitative, logical & verbal drills',
  },
  gd: {
    icon: MessageSquare,
    bg: '#ecfdf5',
    color: '#059669',
    desc: '7-dimension communication scoring',
  },
  programming: {
    icon: Code2,
    bg: '#f0f9ff',
    color: '#0284c7',
    desc: 'Python coding sandbox & test cases',
  },
  hr: {
    icon: UserCheck,
    bg: '#fffbeb',
    color: '#d97706',
    desc: 'STAR-method behavioral interview coach',
  },
};

function statusBadgeClass(status: string): string {
  if (status === 'Strong') return 'badge badge-success';
  if (status === 'In Progress') return 'badge badge-primary';
  if (status === 'Needs Focus') return 'badge badge-warning';
  return 'badge badge-neutral';
}

export default function Dashboard({ onNavigate }: DashboardProps) {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  async function load() {
    setLoading(true);
    setError('');
    try {
      const res = await fetchDashboard();
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not load dashboard.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  if (loading) {
    return (
      <div className="empty-state">
        <div className="spinner-dark" style={{ margin: '0 auto 12px' }} />
        Loading your readiness overview...
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="card">
        <div className="alert alert-error">{error || 'Unable to load dashboard data.'}</div>
        <button type="button" className="btn btn-secondary" onClick={load}>
          <RefreshCw size={15} /> Retry
        </button>
      </div>
    );
  }

  const firstName = data.student.name.split(' ')[0];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Welcome back, {firstName}</h1>
          <p>Preparing for {data.student.target_role} campus placements.</p>
        </div>
        <button type="button" className="btn btn-secondary btn-sm" onClick={load}>
          <RefreshCw size={15} /> Refresh
        </button>
      </div>

      <section className="readiness-banner">
        <div>
          <h2>Placement Readiness Index</h2>
          <p>
            You have completed <strong>{data.total_sessions}</strong> total practice session(s)
            across all four training pillars. Keep your weekly streak going to push past 80%.
          </p>
        </div>
        <div className="readiness-score-box">
          <div>
            <div style={{ fontSize: '0.78rem', opacity: 0.85, fontWeight: 600 }}>OVERALL SCORE</div>
            <div className="readiness-number">{data.readiness_score}%</div>
          </div>
        </div>
      </section>

      <div className="grid-4 mb-3">
        {data.modules.map((mod) => {
          const meta = MODULE_META[mod.key];
          const Icon = meta.icon;
          const pct = mod.total > 0 ? Math.round((mod.completed / mod.total) * 100) : 0;
          return (
            <div
              key={mod.key}
              className="card module-card"
              onClick={() => onNavigate(mod.key)}
              role="button"
              tabIndex={0}
              onKeyDown={(e) => e.key === 'Enter' && onNavigate(mod.key)}
            >
              <div className="flex-between">
                <span className="module-icon" style={{ background: meta.bg, color: meta.color }}>
                  <Icon size={20} />
                </span>
                <span className={statusBadgeClass(mod.status)}>{mod.status}</span>
              </div>

              <div>
                <h3 style={{ fontSize: '1.02rem', fontWeight: 700 }}>{mod.title}</h3>
                <p className="text-muted text-sm">{meta.desc}</p>
              </div>

              <div>
                <div className="flex-between text-sm mb-2">
                  <span style={{ fontWeight: 700 }}>{mod.score}% score</span>
                  <span className="text-muted">
                    {mod.completed}/{mod.total} done
                  </span>
                </div>
                <div className="progress-track">
                  <div
                    className="progress-fill"
                    style={{ width: `${Math.min(100, pct)}%`, background: meta.color }}
                  />
                </div>
              </div>

              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: 6,
                  fontSize: '0.84rem',
                  fontWeight: 600,
                  color: meta.color,
                  marginTop: 'auto',
                }}
              >
                Practice now <ArrowRight size={14} />
              </div>
            </div>
          );
        })}
      </div>

      <div className="grid-2">
        <div className="card">
          <h3 className="card-title">
            <Lightbulb size={18} color="#4f46e5" /> Recommended Next Steps
          </h3>
          <div style={{ display: 'grid', gap: 10 }}>
            {data.recommendations.map((rec, idx) => (
              <div key={idx} className="rec-item">
                <span>•</span>
                <span>{rec}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <h3 className="card-title">
            <Clock size={18} color="#64748b" /> Recent Activity
          </h3>
          {data.recent_activity.length === 0 ? (
            <div className="empty-state" style={{ padding: '24px 12px' }}>
              No attempts yet. Pick any module above to record your first session!
            </div>
          ) : (
            <div className="activity-list">
              {data.recent_activity.map((item, idx) => (
                <div key={idx} className="activity-row">
                  <div>
                    <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>{item.title}</div>
                    <div className="text-muted text-sm">{item.module}</div>
                  </div>
                  <span className="badge badge-primary">{item.score_label}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
