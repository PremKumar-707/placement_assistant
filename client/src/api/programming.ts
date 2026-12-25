import { apiRequest } from './client';

export interface TestCasePreview {
  label: string;
  input: unknown;
  expected: unknown;
}

export interface ProgrammingQuestion {
  id: number;
  title: string;
  problem_statement: string;
  difficulty_level: string;
  language: string;
  function_name: string;
  starter_code: string;
  test_cases: TestCasePreview[];
  hints: string[];
}

export interface TestCaseResult {
  label: string;
  input: unknown;
  expected: unknown;
  actual: unknown;
  passed: boolean;
  error?: string | null;
}

export interface CodingResult {
  id?: number | null;
  question_id: number;
  question_title: string;
  code: string;
  language: string;
  passed: boolean;
  passed_count: number;
  total_count: number;
  test_results: TestCaseResult[];
  error_message?: string | null;
  execution_time: number;
  memory_usage: number;
  created_at?: string;
}

export interface ProgrammingStats {
  total_submissions: number;
  solved_count: number;
  total_questions: number;
  pass_rate: number;
  solved_ids: number[];
}

export function fetchProgrammingQuestions(difficulty?: string): Promise<ProgrammingQuestion[]> {
  const qs = difficulty && difficulty !== 'All' ? `?difficulty=${encodeURIComponent(difficulty)}` : '';
  return apiRequest<ProgrammingQuestion[]>(`/api/programming/questions${qs}`);
}

export function runCode(payload: {
  question_id: number;
  code: string;
  language?: string;
}): Promise<CodingResult> {
  return apiRequest<CodingResult>('/api/programming/run', {
    method: 'POST',
    body: JSON.stringify({ ...payload, language: payload.language || 'python' }),
  });
}

export function submitCode(payload: {
  question_id: number;
  code: string;
  language?: string;
}): Promise<CodingResult> {
  return apiRequest<CodingResult>('/api/programming/submit', {
    method: 'POST',
    body: JSON.stringify({ ...payload, language: payload.language || 'python' }),
  });
}

export function fetchProgrammingHistory(): Promise<CodingResult[]> {
  return apiRequest<CodingResult[]>('/api/programming/history');
}

export function fetchProgrammingStats(): Promise<ProgrammingStats> {
  return apiRequest<ProgrammingStats>('/api/programming/stats');
}
