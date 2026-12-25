import { apiRequest } from './client';

export interface HRQuestion {
  id: number;
  question: string;
  category: string;
  difficulty_level: string;
  sample_tips: string;
}

export interface InterviewResult {
  id: number;
  student_id: number;
  question_id: number;
  question_text: string;
  category: string;
  answer: string;
  feedback: string;
  strengths: string[];
  improvements: string[];
  score: number;
  created_at?: string;
}

export interface HRStats {
  total_answers: number;
  avg_score: number;
  best_score: number;
  categories_practiced: number;
}

export function fetchHRCategories(): Promise<string[]> {
  return apiRequest<string[]>('/api/hr/categories');
}

export function fetchHRQuestions(category?: string): Promise<HRQuestion[]> {
  const qs = category && category !== 'All' ? `?category=${encodeURIComponent(category)}` : '';
  return apiRequest<HRQuestion[]>(`/api/hr/questions${qs}`);
}

export function submitHRAnswer(payload: {
  question_id: number;
  answer: string;
}): Promise<InterviewResult> {
  return apiRequest<InterviewResult>('/api/hr/submit', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function fetchHRHistory(): Promise<InterviewResult[]> {
  return apiRequest<InterviewResult[]>('/api/hr/history');
}

export function fetchHRStats(): Promise<HRStats> {
  return apiRequest<HRStats>('/api/hr/stats');
}
