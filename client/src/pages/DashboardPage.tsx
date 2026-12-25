import { useState } from 'react';
import {
  Brain,
  Code2,
  LayoutDashboard,
  LogOut,
  Menu,
  MessageSquare,
  Sparkles,
  UserCheck,
  X,
} from 'lucide-react';
import type { Student } from '../api/auth';
import Dashboard from '../components/Dashboard';
import AptitudeModule from '../components/AptitudeModule';
import GroupDiscussionModule from '../components/GroupDiscussionModule';
import ProgrammingModule from '../components/ProgrammingModule';
import HRInterviewModule from '../components/HRInterviewModule';

export type ModuleKey = 'dashboard' | 'aptitude' | 'gd' | 'programming' | 'hr';

interface DashboardPageProps {
  student: Student;
  onLogout: () => void;
}

const NAV_ITEMS: { key: ModuleKey; label: string; icon: typeof LayoutDashboard }[] = [
  { key: 'dashboard', label: 'Overview', icon: LayoutDashboard },
  { key: 'aptitude', label: 'Aptitude Test', icon: Brain },
  { key: 'gd', label: 'Group Discussion', icon: MessageSquare },
  { key: 'programming', label: 'Programming Lab', icon: Code2 },
  { key: 'hr', label: 'HR Interview', icon: UserCheck },
];

export default function DashboardPage({ student, onLogout }: DashboardPageProps) {
  const [active, setActive] = useState<ModuleKey>('dashboard');
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const initials = student.name
    .split(' ')
    .map((p) => p[0])
    .join('')
    .toUpperCase()
    .slice(0, 2);

  function selectModule(key: ModuleKey) {
    setActive(key);
    setSidebarOpen(false);
  }

  return (
    <div>
      <header className="mobile-topbar">
        <div className="brand-mark">
          <span className="brand-icon"><Sparkles size={18} /></span>
          <span>PlaceAI</span>
        </div>
        <button
          type="button"
          className="btn btn-ghost"
          style={{ color: '#fff' }}
          onClick={() => setSidebarOpen((v) => !v)}
          aria-label="Toggle navigation"
        >
          {sidebarOpen ? <X size={20} /> : <Menu size={20} />}
        </button>
      </header>

      <div className="app-shell">
        <aside className={`sidebar ${sidebarOpen ? 'open' : ''}`}>
          <div className="sidebar-brand">
            <span className="brand-icon"><Sparkles size={19} /></span>
            <span>PlaceAI</span>
          </div>

          <div className="sidebar-label">Training Modules</div>
          <nav className="nav-list">
            {NAV_ITEMS.map(({ key, label, icon: Icon }) => (
              <button
                key={key}
                type="button"
                className={`nav-item ${active === key ? 'active' : ''}`}
                onClick={() => selectModule(key)}
              >
                <Icon size={18} />
                <span>{label}</span>
              </button>
            ))}
          </nav>

          <div className="sidebar-footer">
            <div className="user-chip">
              <div className="avatar">{initials || 'ST'}</div>
              <div className="user-chip-info">
                <div className="user-chip-name">{student.name}</div>
                <div className="user-chip-role">{student.target_role}</div>
              </div>
            </div>
            <button type="button" className="nav-item" onClick={onLogout}>
              <LogOut size={17} />
              <span>Sign Out</span>
            </button>
          </div>
        </aside>

        <main className="main-content">
          {active === 'dashboard' && <Dashboard onNavigate={selectModule} />}
          {active === 'aptitude' && <AptitudeModule />}
          {active === 'gd' && <GroupDiscussionModule />}
          {active === 'programming' && <ProgrammingModule />}
          {active === 'hr' && <HRInterviewModule />}
        </main>
      </div>
    </div>
  );
}
