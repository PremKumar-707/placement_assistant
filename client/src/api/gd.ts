import { apiRequest } from './client';

export interface GDTopic {
  id: number;
  topic: string;
  description: string;
  category: string;
  difficulty_level: string;
  key_points: string[];
}

export interface GDFeedback {
  id: number;
  student_id: number;
  topic_id: number;
  topic_title: string;
  transcript: string;
  communication: number;
  fluency: number;
  grammar: number;
  vocabulary: number;
  confidence: number;
  content_relevance: number;
  participation: number;
  total_score: number;
  strengths: string[];
  improvements: string[];
  summary: string;
  created_at?: string;
}

export interface GDStats {
  total_sessions: number;
  avg_score: number;
  best_score: number;
  averages: Record<string, number>;
}

export function fetchGDTopics(): Promise<GDTopic[]> {
  return apiRequest<GDTopic[]>('/api/gd/topics');
}

export function submitGDResponse(payload: {
  topic_id: number;
  transcript: string;
}): Promise<GDFeedback> {
  return apiRequest<GDFeedback>('/api/gd/submit', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function fetchGDHistory(): Promise<GDFeedback[]> {
  return apiRequest<GDFeedback[]>('/api/gd/history');
}

export function fetchGDStats(): Promise<GDStats> {
  return apiRequest<GDStats>('/api/gd/stats');
}
