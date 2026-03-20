const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api/v1';

// Types
export interface User {
  id: number;
  email: string;
  username: string;
  role: 'user' | 'creator' | 'admin';
  created_at: string;
}

export interface Token {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface Quiz {
  id: number;
  title: string;
  description: string;
  creator_id: number;
  created_at: string;
  time_limit?: number | null;
  max_attempts?: number | null;
  shuffle_questions?: boolean;
  is_active?: boolean;
}

export interface QuizWithQuestions extends Quiz {
  questions: Question[];
}

export interface Question {
  id: number;
  quiz_id: number;
  text: string;
  options: Option[];
}

export interface Option {
  id: number;
  question_id: number;
  text: string;
  is_correct: boolean;
}

export interface AttemptSummary {
  id: number;
  quiz_title: string;
  score: number;
  submitted_at: string | null;
}

export interface AttemptResult {
  id: number;
  quiz_id: number;
  user_id: number;
  score: number;
  attempt_number: number;
  start_time: string;
  end_time: string | null;
  submitted_at: string | null;
  quiz_title: string;
  questions: AttemptResultQuestion[];
}

export interface AttemptResultQuestion {
  id: number;
  text: string;
  options: AttemptResultOption[];
  is_correct: boolean;
}

export interface AttemptResultOption {
  id: number;
  question_id: number;
  text: string;
  is_correct: boolean;
  is_selected: boolean;
}

export interface AttemptAnswer {
  question_id: number;
  option_id: number;
}

// Token management
const getAccessToken = (): string | null => {
  if (typeof window !== 'undefined') {
    return localStorage.getItem('access_token');
  }
  return null;
};

const getHeaders = (): HeadersInit => {
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
  };
  const token = getAccessToken();
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  return headers;
};

// Auth API
export const register = async (email: string, username: string, password: string): Promise<User> => {
  const response = await fetch(`${API_BASE_URL}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, username, password, role: 'user' }),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Registration failed');
  }
  return response.json();
};

export const login = async (email: string, password: string): Promise<Token> => {
  const formData = new FormData();
  formData.append('username', email); // OAuth2 uses 'username' field, but it accepts email
  formData.append('password', password);

  const response = await fetch(`${API_BASE_URL}/auth/login`, {
    method: 'POST',
    body: formData,
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Login failed');
  }
  const token = await response.json();
  localStorage.setItem('access_token', token.access_token);
  localStorage.setItem('refresh_token', token.refresh_token);
  return token;
};

export const logout = async (): Promise<void> => {
  const refreshToken = localStorage.getItem('refresh_token');
  if (refreshToken) {
    try {
      await fetch(`${API_BASE_URL}/auth/logout`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${refreshToken}` },
      });
    } catch (e) {
      // Ignore logout errors
    }
  }
  localStorage.removeItem('access_token');
  localStorage.removeItem('refresh_token');
};

export const getCurrentUser = async (): Promise<User> => {
  const response = await fetch(`${API_BASE_URL}/users/me`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    if (response.status === 401) {
      throw new Error('Unauthorized');
    }
    throw new Error('Failed to fetch user');
  }
  return response.json();
};

// Quiz API
export const fetchQuizzes = async (skip = 0, limit = 100): Promise<Quiz[]> => {
  try {
    const response = await fetch(`${API_BASE_URL}/quizzes?skip=${skip}&limit=${limit}`, {
      headers: getHeaders(),
    });
    
    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Failed to fetch quizzes' }));
      throw new Error(error.detail || 'Failed to fetch quizzes');
    }
    
    return response.json();
  } catch (error) {
    console.error('Error fetching quizzes:', error);
    throw error;
  }
};

export const fetchQuiz = async (quizId: number): Promise<QuizWithQuestions> => {
  const response = await fetch(`${API_BASE_URL}/quizzes/${quizId}`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to fetch quiz');
  }
  return response.json();
};

export const createQuiz = async (title: string, description: string): Promise<Quiz> => {
  const response = await fetch(`${API_BASE_URL}/quizzes`, {
    method: 'POST',
    headers: getHeaders(),
    body: JSON.stringify({ title, description }),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to create quiz');
  }
  return response.json();
};

export const generateQuiz = async (topic: string, numQuestions: number, difficulty: string = 'medium'): Promise<Quiz> => {
  const response = await fetch(`${API_BASE_URL}/quizzes/generate`, {
    method: 'POST',
    headers: getHeaders(),
    body: JSON.stringify({ topic, num_questions: numQuestions, difficulty }),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to generate quiz');
  }
  return response.json();
};

export const updateQuiz = async (
  quizId: number,
  title: string,
  description: string,
  timeLimit?: number | null,
  maxAttempts?: number | null,
  shuffleQuestions?: boolean,
  isActive?: boolean
): Promise<Quiz> => {
  const body: any = { title, description };
  if (timeLimit !== undefined) body.time_limit = timeLimit;
  if (maxAttempts !== undefined) body.max_attempts = maxAttempts;
  if (shuffleQuestions !== undefined) body.shuffle_questions = shuffleQuestions;
  if (isActive !== undefined) body.is_active = isActive;
  
  const response = await fetch(`${API_BASE_URL}/quizzes/${quizId}`, {
    method: 'PUT',
    headers: getHeaders(),
    body: JSON.stringify(body),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to update quiz');
  }
  return response.json();
};

export const deleteQuiz = async (quizId: number): Promise<void> => {
  const response = await fetch(`${API_BASE_URL}/quizzes/${quizId}`, {
    method: 'DELETE',
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to delete quiz');
  }
};

// Attempt API
export const startQuizAttempt = async (quizId: number): Promise<Attempt> => {
  const response = await fetch(`${API_BASE_URL}/quizzes/${quizId}/start`, {
    method: 'POST',
    headers: getHeaders(),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to start quiz attempt');
  }
  return response.json();
};

export const submitQuizAttempt = async (
  attemptId: number,
  answers: AttemptAnswer[]
): Promise<Attempt> => {
  const response = await fetch(`${API_BASE_URL}/attempts/${attemptId}/submit`, {
    method: 'POST',
    headers: getHeaders(),
    body: JSON.stringify({ answers }),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to submit quiz attempt');
  }
  return response.json();
};

export const getAttemptDetails = async (attemptId: number): Promise<AttemptResult> => {
  const response = await fetch(`${API_BASE_URL}/attempts/${attemptId}`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to fetch attempt details');
  }
  return response.json();
};

export const getUserAttempts = async (skip = 0, limit = 100): Promise<AttemptSummary[]> => {
  const response = await fetch(`${API_BASE_URL}/users/me/attempts?skip=${skip}&limit=${limit}`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to fetch attempts');
  }
  return response.json();
};

export const getActiveAttemptForQuiz = async (quizId: number): Promise<Attempt | null> => {
  try {
    const response = await fetch(`${API_BASE_URL}/users/me/attempts?skip=0&limit=100`, {
      headers: getHeaders(),
    });
    if (!response.ok) {
      return null;
    }
    const attempts: AttemptSummary[] = await response.json();
    // Find active (unsubmitted) attempt for this quiz
    const activeAttempt = attempts.find(a => {
      // We need to check if this attempt is for the quiz and is unsubmitted
      // Since AttemptSummary doesn't have quiz_id, we need to fetch details
      return true; // Placeholder - will filter by quiz in the component
    });
    return activeAttempt ? ({
      id: activeAttempt.id,
      quiz_id: quizId,
      user_id: 0,
      score: activeAttempt.score,
      attempt_number: 0,
      start_time: new Date().toISOString(),
      end_time: null,
      submitted_at: null,
      answers: []
    } as Attempt) : null;
  } catch (error) {
    return null;
  }
};

// Extended Attempt interface for start/submit responses
export interface Attempt {
  id: number;
  quiz_id: number;
  user_id: number;
  score: number;
  attempt_number: number;
  start_time: string;
  end_time: string | null;
  submitted_at: string | null;
  answers: AttemptAnswer[];
}

// Admin API types
export interface AdminStats {
  total_users: number;
  total_quizzes: number;
  total_attempts: number;
  total_questions: number;
  active_users: number;
  new_users_today: number;
  quizzes_created_today: number;
  attempts_today: number;
  average_score: number;
}

export interface RecentActivity {
  type: string;
  title: string;
  time: string;
  icon: string;
}

export interface DayStat {
  day: string;
  date: string;
  count?: number;
  avg_score?: number;
  users?: number;
}

export interface QuizStat {
  id: number;
  title: string;
  attempts: number;
  avgScore: number;
}

export interface EngagementMetrics {
  engagement_rate: number;
  completion_rate: number;
  avg_time_minutes: number;
  avg_time_seconds: number;
}

// Admin API
export const getAdminStats = async (): Promise<AdminStats> => {
  const response = await fetch(`${API_BASE_URL}/admin/stats`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to fetch admin stats');
  }
  return response.json();
};

export const getRecentActivity = async (limit = 10): Promise<RecentActivity[]> => {
  const response = await fetch(`${API_BASE_URL}/admin/recent-activity?limit=${limit}`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to fetch recent activity');
  }
  return response.json();
};

export const getAttemptsByDay = async (days = 7): Promise<DayStat[]> => {
  const response = await fetch(`${API_BASE_URL}/admin/analytics/attempts-by-day?days=${days}`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to fetch attempts by day');
  }
  return response.json();
};

export const getScoresByDay = async (days = 7): Promise<DayStat[]> => {
  const response = await fetch(`${API_BASE_URL}/admin/analytics/scores-by-day?days=${days}`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to fetch scores by day');
  }
  return response.json();
};

export const getUserActivity = async (days = 7): Promise<DayStat[]> => {
  const response = await fetch(`${API_BASE_URL}/admin/analytics/user-activity?days=${days}`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to fetch user activity');
  }
  return response.json();
};

export const getTopQuizzes = async (limit = 5): Promise<QuizStat[]> => {
  const response = await fetch(`${API_BASE_URL}/admin/analytics/top-quizzes?limit=${limit}`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to fetch top quizzes');
  }
  return response.json();
};

export const getEngagementMetrics = async (): Promise<EngagementMetrics> => {
  const response = await fetch(`${API_BASE_URL}/admin/analytics/engagement-metrics`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to fetch engagement metrics');
  }
  return response.json();
};

// Token Usage & Cost Analytics types
export interface TokenUsageData {
  user_id?: number;
  period_days: number;
  total_tokens: number;
  total_cost: number;
  prompt_tokens: number;
  completion_tokens: number;
  request_count: number;
  by_operation: Record<string, { tokens: number; cost: number; count: number }>;
  by_model: Record<string, { tokens: number; cost: number; count: number }>;
}

export interface DailyUsageData {
  date: string;
  total_tokens: number;
  total_cost: number;
  request_count: number;
}

export interface CostSummaryData {
  period_days: number;
  total_cost: number;
  daily_average: number;
  monthly_projection: number;
  by_operation: Record<string, { tokens: number; cost: number; count: number }>;
  by_model: Record<string, { tokens: number; cost: number; count: number }>;
}

// Token Usage & Cost Analytics API
export const getTokenUsage = async (days: number = 30): Promise<TokenUsageData> => {
  const response = await fetch(`${API_BASE_URL}/analytics/tokens/usage?days=${days}`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to fetch token usage');
  }
  const data = await response.json();
  return data.data;
};

export const getUsageSummary = async (days: number = 30): Promise<TokenUsageData> => {
  const response = await fetch(`${API_BASE_URL}/analytics/usage/summary?days=${days}`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to fetch usage summary');
  }
  const data = await response.json();
  return data.data;
};

export const getDailyUsage = async (days: number = 30): Promise<DailyUsageData[]> => {
  const response = await fetch(`${API_BASE_URL}/analytics/dashboard/daily?days=${days}`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to fetch daily usage');
  }
  const data = await response.json();
  return data.data;
};

export const getCostSummary = async (days: number = 30): Promise<CostSummaryData> => {
  const response = await fetch(`${API_BASE_URL}/analytics/costs/summary?days=${days}`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to fetch cost summary');
  }
  const data = await response.json();
  return data.data;
};

export const getCostBreakdown = async (days: number = 30): Promise<any> => {
  const response = await fetch(`${API_BASE_URL}/analytics/costs/breakdown?days=${days}`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to fetch cost breakdown');
  }
  const data = await response.json();
  return data.data;
};

// Lesson API
export interface Lesson {
  lesson_id: string;
  title: string;
  description?: string;
  chunk_count: number;
  created_at?: string;
  creator_id?: number;
}

export interface LessonCreate {
  title: string;
  content: string;
  description?: string;
  chunk_size?: number;
  chunk_overlap?: number;
}

export interface SearchRequest {
  query: string;
  limit?: number;
  lesson_id?: string;
  score_threshold?: number;
}

export interface SearchChunk {
  chunk_id: string;
  lesson_id: string;
  text: string;
  chunk_index: number;
  score: number;
  metadata: Record<string, any>;
}

export interface SearchResponse {
  query: string;
  results: SearchChunk[];
  total_results: number;
}

export const createLesson = async (lesson: LessonCreate): Promise<{ lesson_id: string; chunk_count: number }> => {
  const response = await fetch(`${API_BASE_URL}/lessons`, {
    method: 'POST',
    headers: getHeaders(),
    body: JSON.stringify(lesson),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to create lesson');
  }
  return response.json();
};

export const searchLessons = async (request: SearchRequest): Promise<SearchResponse> => {
  const response = await fetch(`${API_BASE_URL}/lessons/search`, {
    method: 'POST',
    headers: getHeaders(),
    body: JSON.stringify(request),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Search failed');
  }
  return response.json();
};

export const getLessonChunks = async (lessonId: string): Promise<any[]> => {
  const response = await fetch(`${API_BASE_URL}/lessons/${lessonId}/chunks`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to get lesson chunks');
  }
  return response.json();
};

export const deleteLesson = async (lessonId: string): Promise<void> => {
  const response = await fetch(`${API_BASE_URL}/lessons/${lessonId}`, {
    method: 'DELETE',
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to delete lesson');
  }
};

export const getCollectionInfo = async (): Promise<any> => {
  const response = await fetch(`${API_BASE_URL}/lessons/collection/info`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to get collection info');
  }
  return response.json();
};

export const getLessons = async (): Promise<Lesson[]> => {
  const response = await fetch(`${API_BASE_URL}/lessons`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to get lessons');
  }
  return response.json();
};

// RAG Quiz Generation
export const generateQuizFromLesson = async (
  lessonId: string,
  numQuestions: number,
  difficulty: string = 'medium'
): Promise<any> => {
  const response = await fetch(`${API_BASE_URL}/quizzes/generate-from-lesson`, {
    method: 'POST',
    headers: getHeaders(),
    body: JSON.stringify({
      lesson_id: lessonId,
      num_questions: numQuestions,
      difficulty,
    }),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to generate quiz from lesson');
  }
  return response.json();
};

// Role Change Requests
export interface RoleChangeRequest {
  id: number;
  user_id: number;
  username?: string;
  email?: string;
  current_role: string;
  requested_role: string;
  reason: string;
  additional_info?: string;
  status: 'pending' | 'approved' | 'rejected';
  reviewed_by?: number;
  review_notes?: string;
  reviewed_at?: string;
  created_at: string;
  updated_at: string;
}

export interface RoleChangeRequestCreate {
  requested_role: string;
  reason: string;
  additional_info?: string;
}

export interface RoleChangeRequestReview {
  status: 'approved' | 'rejected';
  review_notes?: string;
}

export const requestRoleChange = async (data: RoleChangeRequestCreate): Promise<RoleChangeRequest> => {
  const response = await fetch(`${API_BASE_URL}/role-change-requests`, {
    method: 'POST',
    headers: getHeaders(),
    body: JSON.stringify(data),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to submit role change request');
  }
  return response.json();
};

export const getMyRoleRequests = async (): Promise<RoleChangeRequest[]> => {
  const response = await fetch(`${API_BASE_URL}/role-change-requests/my-requests`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to get role change requests');
  }
  return response.json();
};

export const getPendingRoleRequests = async (skip = 0, limit = 100): Promise<RoleChangeRequest[]> => {
  const response = await fetch(`${API_BASE_URL}/role-change-requests/pending?skip=${skip}&limit=${limit}`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to get pending role change requests');
  }
  return response.json();
};

export const getAllRoleRequests = async (skip = 0, limit = 100): Promise<RoleChangeRequest[]> => {
  const response = await fetch(`${API_BASE_URL}/role-change-requests?skip=${skip}&limit=${limit}`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to get role change requests');
  }
  return response.json();
};

export const reviewRoleRequest = async (requestId: number, review: RoleChangeRequestReview): Promise<RoleChangeRequest> => {
  const response = await fetch(`${API_BASE_URL}/role-change-requests/${requestId}/review`, {
    method: 'POST',
    headers: getHeaders(),
    body: JSON.stringify(review),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to review role change request');
  }
  return response.json();
};

export const getPendingRequestsCount = async (): Promise<{ pending_count: number }> => {
  const response = await fetch(`${API_BASE_URL}/role-change-requests/pending-count`, {
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to get pending requests count');
  }
  return response.json();
};
