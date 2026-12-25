import { useEffect, useState } from 'react';
import { fetchCurrentStudent, logoutStudent } from './api/auth';
import type { Student } from './api/auth';
import { getToken } from './api/client';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import DashboardPage from './pages/DashboardPage';

type AuthView = 'login' | 'register';

export default function App() {
  const [student, setStudent] = useState<Student | null>(null);
  const [checking, setChecking] = useState(true);
  const [authView, setAuthView] = useState<AuthView>('login');

  useEffect(() => {
    const token = getToken();
    if (!token) {
      setChecking(false);
      return;
    }
    fetchCurrentStudent()
      .then((user) => setStudent(user))
      .catch(() => {
        logoutStudent();
        setStudent(null);
      })
      .finally(() => setChecking(false));
  }, []);

  if (checking) {
    return (
      <div className="loading-screen">
        <div className="spinner-dark" />
        <p>Loading PlaceAI workspace...</p>
      </div>
    );
  }

  if (!student) {
    if (authView === 'register') {
      return (
        <RegisterPage
          onSuccess={(user) => setStudent(user)}
          onSwitchToLogin={() => setAuthView('login')}
        />
      );
    }
    return (
      <LoginPage
        onSuccess={(user) => setStudent(user)}
        onSwitchToRegister={() => setAuthView('register')}
      />
    );
  }

  return (
    <DashboardPage
      student={student}
      onLogout={() => {
        logoutStudent();
        setStudent(null);
        setAuthView('login');
      }}
    />
  );
}
