import { apiRequest } from './client';

export interface SyllabusFormula {
  label: string;
  expression: string;
  note: string;
}

export interface SyllabusWorkedExample {
  problem: string;
  steps: string[];
  answer: string;
}

export interface SyllabusQuestion {
  id: number;
  topic_id: number;
  topic_slug: string;
  topic_title: string;
  category: string;
  question: string;
  option_a: string;
  option_b: string;
  option_c: string;
  option_d: string;
  difficulty_level: string;
}

export type TopicStatus = 'not_started' | 'in_progress' | 'completed';

export interface SyllabusTopicSummary {
  id: number;
  slug: string;
  title: string;
  category: string;
  description: string;
  difficulty_level: string;
  estimated_minutes: number;
  order_index: number;
  question_count: number;
  is_completed: boolean;
  completed_at?: string | null;
  mcqs_attempted: number;
  mcqs_correct: number;
  accuracy: number;
  status: TopicStatus;
  key_concepts: string[];
}

export interface SyllabusTopicDetail extends SyllabusTopicSummary {
  overview: string;
  formulas: SyllabusFormula[];
  worked_examples: SyllabusWorkedExample[];
  tips: string[];
  questions: SyllabusQuestion[];
}

export interface SyllabusCategorySummary {
  name: string;
  description: string;
  total_topics: number;
  completed_topics: number;
  in_progress_topics: number;
  total_questions: number;
  mcqs_attempted: number;
  mcqs_correct: number;
  accuracy: number;
  progress_percent: number;
  topics: SyllabusTopicSummary[];
}

export interface SyllabusOverviewStats {
  total_topics: number;
  completed_topics: number;
  in_progress_topics: number;
  completion_percent: number;
  total_questions: number;
  mcqs_attempted: number;
  mcqs_correct: number;
  mcq_accuracy: number;
  mock_tests_taken: number;
  avg_mock_score: number;
  best_mock_score: number;
}

export interface SyllabusOverview {
  stats: SyllabusOverviewStats;
  categories: SyllabusCategorySummary[];
}

export interface SyllabusPracticeResult {
  question_id: number;
  selected_answer: string;
  correct_answer: string;
  is_correct: boolean;
  explanation: string;
  mcqs_attempted: number;
  mcqs_correct: number;
  accuracy: number;
  status: TopicStatus;
}

export interface SyllabusMockStartResponse {
  title: string;
  category: string;
  difficulty: string;
  total_questions: number;
  duration_seconds: number;
  questions: SyllabusQuestion[];
}

export interface SyllabusMockAnswerReview {
  question_id: number;
  topic_slug: string;
  topic_title: string;
  category: string;
  difficulty_level: string;
  question: string;
  option_a: string;
  option_b: string;
  option_c: string;
  option_d: string;
  selected_answer?: string | null;
  correct_answer: string;
  is_correct: boolean;
  explanation: string;
}

export interface SyllabusMockBreakdownItem {
  name: string;
  slug?: string | null;
  category?: string | null;
  total: number;
  attempted: number;
  correct: number;
  accuracy: number;
}

export interface SyllabusMockTestResult {
  id: number;
  title: string;
  category: string;
  total_questions: number;
  attempted_count: number;
  correct_count: number;
  incorrect_count: number;
  skipped_count: number;
  score_percent: number;
  accuracy_percent: number;
  time_taken_seconds: number;
  avg_time_per_question: number;
  verdict: string;
  category_breakdown: SyllabusMockBreakdownItem[];
  topic_breakdown: SyllabusMockBreakdownItem[];
  strong_topics: string[];
  weak_topics: string[];
  answers_detail: SyllabusMockAnswerReview[];
  created_at?: string | null;
}

export interface SyllabusMockHistoryItem {
  id: number;
  title: string;
  category: string;
  total_questions: number;
  correct_count: number;
  score_percent: number;
  time_taken_seconds: number;
  verdict: string;
  created_at?: string | null;
}

export function fetchSyllabusOverview(): Promise<SyllabusOverview> {
  return apiRequest<SyllabusOverview>('/api/syllabus/overview');
}

export function fetchSyllabusTopic(slug: string): Promise<SyllabusTopicDetail> {
  return apiRequest<SyllabusTopicDetail>(`/api/syllabus/topics/${encodeURIComponent(slug)}`);
}

export function setTopicCompleted(
  slug: string,
  completed: boolean
): Promise<SyllabusTopicSummary> {
  return apiRequest<SyllabusTopicSummary>(
    `/api/syllabus/topics/${encodeURIComponent(slug)}/complete`,
    {
      method: 'POST',
      body: JSON.stringify({ completed }),
    }
  );
}

export function submitSyllabusPractice(
  slug: string,
  payload: { question_id: number; selected_answer: string }
): Promise<SyllabusPracticeResult> {
  return apiRequest<SyllabusPracticeResult>(
    `/api/syllabus/topics/${encodeURIComponent(slug)}/practice/submit`,
    {
      method: 'POST',
      body: JSON.stringify(payload),
    }
  );
}

export function startSyllabusMockTest(payload: {
  category: string;
  difficulty: string;
  question_count: number;
}): Promise<SyllabusMockStartResponse> {
  return apiRequest<SyllabusMockStartResponse>('/api/syllabus/mock-tests/start', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function submitSyllabusMockTest(payload: {
  title: string;
  category: string;
  time_taken_seconds: number;
  answers: { question_id: number; selected_answer: string | null }[];
}): Promise<SyllabusMockTestResult> {
  return apiRequest<SyllabusMockTestResult>('/api/syllabus/mock-tests/submit', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function fetchSyllabusMockHistory(): Promise<SyllabusMockHistoryItem[]> {
  return apiRequest<SyllabusMockHistoryItem[]>('/api/syllabus/mock-tests/history');
}

export function fetchSyllabusMockDetail(testId: number): Promise<SyllabusMockTestResult> {
  return apiRequest<SyllabusMockTestResult>(`/api/syllabus/mock-tests/${testId}`);
}
