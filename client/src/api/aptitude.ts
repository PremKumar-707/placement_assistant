import { apiRequest } from './client';

export interface AptitudeQuestion {
  id: number;
  question: string;
  option_a: string;
  option_b: string;
  option_c: string;
  option_d: string;
  difficulty_level: string;
  topic: string;
}

export interface AptitudeAnswerResult {
  id: number;
  question_id: number;
  selected_answer: string;
  correct_answer: string;
  is_correct: boolean;
  explanation: string;
  time_taken?: number;
}

export interface AptitudeHistoryItem {
  id: number;
  question_id: number;
  question: string;
  topic: string;
  difficulty_level: string;
  selected_answer: string;
  correct_answer: string;
  is_correct: boolean;
  time_taken?: number;
  created_at?: string;
}

export interface AptitudeTopicStat {
  topic: string;
  attempted: number;
  correct: number;
  accuracy: number;
}

export interface AptitudeStats {
  total_attempted: number;
  total_correct: number;
  accuracy: number;
  avg_time_seconds: number;
  by_topic: AptitudeTopicStat[];
}

export function fetchAptitudeTopics(): Promise<string[]> {
  return apiRequest<string[]>('/api/aptitude/topics');
}

export function fetchAptitudeQuestions(params?: {
  topic?: string;
  difficulty?: string;
  limit?: number;
}): Promise<AptitudeQuestion[]> {
  const qs = new URLSearchParams();
  if (params?.topic && params.topic !== 'All') qs.set('topic', params.topic);
  if (params?.difficulty && params.difficulty !== 'All') qs.set('difficulty', params.difficulty);
  if (params?.limit) qs.set('limit', String(params.limit));
  const query = qs.toString();
  return apiRequest<AptitudeQuestion[]>(`/api/aptitude/questions${query ? `?${query}` : ''}`);
}

export function submitAptitudeAnswer(payload: {
  question_id: number;
  selected_answer: string;
  time_taken?: number;
}): Promise<AptitudeAnswerResult> {
  return apiRequest<AptitudeAnswerResult>('/api/aptitude/submit', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function fetchAptitudeHistory(): Promise<AptitudeHistoryItem[]> {
  return apiRequest<AptitudeHistoryItem[]>('/api/aptitude/history');
}

export function fetchAptitudeStats(): Promise<AptitudeStats> {
  return apiRequest<AptitudeStats>('/api/aptitude/stats');
}
