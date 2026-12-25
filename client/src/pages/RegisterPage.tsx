import { useState } from 'react';
import type { FormEvent } from 'react';
import { Brain, Code2, MessageSquare, Sparkles, UserCheck } from 'lucide-react';
import { registerStudent } from '../api/auth';
import type { Student } from '../api/auth';

interface RegisterPageProps {
  onSuccess: (student: Student) => void;
  onSwitchToLogin: () => void;
}

const TARGET_ROLES = [
  'Software Engineer',
  'Full Stack Developer',
  'Data Analyst',
  'Machine Learning Engineer',
  'Backend Engineer',
  'Frontend Engineer',
  'DevOps / Cloud Engineer',
];

export default function RegisterPage({ onSuccess, onSwitchToLogin }: RegisterPageProps) {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [targetRole, setTargetRole] = useState('Software Engineer');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError('');
    if (password.length < 6) {
      setError('Password must be at least 6 characters.');
      return;
    }
    setLoading(true);
    try {
      const res = await registerStudent({
        name,
        email,
        password,
        target_role: targetRole,
      });
      onSuccess(res.student);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Registration failed.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-wrapper">
      <section className="auth-hero">
        <div className="brand-mark">
          <span className="brand-icon"><Sparkles size={20} /></span>
          <span>PlaceAI</span>
        </div>

        <div className="auth-hero-body">
          <h1>Build real interview confidence before placement day.</h1>
          <p>
            Track your readiness score across every round companies test — quantitatively,
            communicatively, and technically.
          </p>
          <div className="auth-features">
            <div className="auth-feature">
              <Brain size={18} />
              <span>Quantitative, Logical &amp; Verbal question banks</span>
            </div>
            <div className="auth-feature">
              <MessageSquare size={18} />
              <span>Actionable GD critiques on fluency, grammar &amp; relevance</span>
            </div>
            <div className="auth-feature">
              <Code2 size={18} />
              <span>Run &amp; submit Python algorithms with live test feedback</span>
            </div>
            <div className="auth-feature">
              <UserCheck size={18} />
              <span>Behavioral, situational &amp; leadership HR prompts</span>
            </div>
          </div>
        </div>

        <div className="auth-hero-footer">
          Your progress is saved locally in SQLite and synced to your dashboard.
        </div>
      </section>

      <section className="auth-panel">
        <div className="auth-card">
          <h2>Create your account</h2>
          <p className="auth-subtitle">Start tracking your placement readiness score today.</p>

          {error && <div className="alert alert-error">{error}</div>}

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label htmlFor="reg-name">Full name</label>
              <input
                id="reg-name"
                type="text"
                className="input"
                placeholder="Aarav Sharma"
                value={name}
                onChange={(e) => setName(e.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="reg-email">Email address</label>
              <input
                id="reg-email"
                type="email"
                className="input"
                placeholder="aarav@college.edu"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="reg-role">Target role</label>
              <select
                id="reg-role"
                className="select"
                value={targetRole}
                onChange={(e) => setTargetRole(e.target.value)}
              >
                {TARGET_ROLES.map((role) => (
                  <option key={role} value={role}>
                    {role}
                  </option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="reg-password">Password</label>
              <input
                id="reg-password"
                type="password"
                className="input"
                placeholder="Minimum 6 characters"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                minLength={6}
              />
            </div>

            <button type="submit" className="btn btn-primary btn-full mt-2" disabled={loading}>
              {loading && <span className="spinner" />}
              {loading ? 'Creating account...' : 'Create Account'}
            </button>
          </form>

          <p className="auth-switch">
            Already registered?{' '}
            <button type="button" className="link-btn" onClick={onSwitchToLogin}>
              Sign in
            </button>
          </p>
        </div>
      </section>
    </div>
  );
}
