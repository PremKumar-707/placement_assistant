import { useState } from 'react';
import type { FormEvent } from 'react';
import { Brain, Code2, MessageSquare, Sparkles, UserCheck } from 'lucide-react';
import { loginStudent } from '../api/auth';
import type { Student } from '../api/auth';

interface LoginPageProps {
  onSuccess: (student: Student) => void;
  onSwitchToRegister: () => void;
}

export default function LoginPage({ onSuccess, onSwitchToRegister }: LoginPageProps) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const res = await loginStudent({ email, password });
      onSuccess(res.student);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Sign in failed.');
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
          <h1>Crack your campus placements with AI-guided practice.</h1>
          <p>
            One focused workspace covering Aptitude, Group Discussions, Live Python Coding,
            and HR Interviews — with instant rubric scoring and tailored feedback.
          </p>
          <div className="auth-features">
            <div className="auth-feature">
              <Brain size={18} />
              <span>Timed Aptitude quizzes with step-by-step explanations</span>
            </div>
            <div className="auth-feature">
              <MessageSquare size={18} />
              <span>7-dimension Group Discussion communication feedback</span>
            </div>
            <div className="auth-feature">
              <Code2 size={18} />
              <span>Interactive Python coding sandbox with automated test cases</span>
            </div>
            <div className="auth-feature">
              <UserCheck size={18} />
              <span>HR Interview coach with STAR-method scoring</span>
            </div>
          </div>
        </div>

        <div className="auth-hero-footer">
          AI-Based Placement Training Assistant • Local SQLite + FastAPI
        </div>
      </section>

      <section className="auth-panel">
        <div className="auth-card">
          <h2>Welcome back</h2>
          <p className="auth-subtitle">Sign in to continue your placement preparation.</p>

          {error && <div className="alert alert-error">{error}</div>}

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label htmlFor="login-email">Email address</label>
              <input
                id="login-email"
                type="email"
                className="input"
                placeholder="you@college.edu"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="login-password">Password</label>
              <input
                id="login-password"
                type="password"
                className="input"
                placeholder="Enter your password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>

            <button type="submit" className="btn btn-primary btn-full mt-2" disabled={loading}>
              {loading && <span className="spinner" />}
              {loading ? 'Signing in...' : 'Sign In'}
            </button>
          </form>

          <p className="auth-switch">
            New to PlaceAI?{' '}
            <button type="button" className="link-btn" onClick={onSwitchToRegister}>
              Create an account
            </button>
          </p>
        </div>
      </section>
    </div>
  );
}
