import { apiRequest, clearToken, setToken } from './client';

export interface Student {
  id: number;
  name: string;
  email: string;
  target_role: string;
  created_at?: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  student: Student;
}

export interface ModuleSummary {
  key: 'aptitude' | 'gd' | 'programming' | 'hr';
  title: string;
  score: number;
  completed: number;
  total: number;
  status: string;
}

export interface RecentActivity {
  module: string;
  title: string;
  score_label: string;
  timestamp?: string;
}

export interface DashboardData {
  student: Student;
  readiness_score: number;
  total_sessions: number;
  modules: ModuleSummary[];
  recent_activity: RecentActivity[];
  recommendations: string[];
}

export async function registerStudent(payload: {
  name: string;
  email: string;
  password: string;
  target_role: string;
}): Promise<AuthResponse> {
  const data = await apiRequest<AuthResponse>('/api/auth/register', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
  setToken(data.access_token);
  return data;
}

export async function loginStudent(payload: {
  email: string;
  password: string;
}): Promise<AuthResponse> {
  const data = await apiRequest<AuthResponse>('/api/auth/login', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
  setToken(data.access_token);
  return data;
}

export async function fetchCurrentStudent(): Promise<Student> {
  return apiRequest<Student>('/api/auth/me');
}

export async function fetchDashboard(): Promise<DashboardData> {
  return apiRequest<DashboardData>('/api/auth/dashboard');
}

export function logoutStudent(): void {
  clearToken();
}
