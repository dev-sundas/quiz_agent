'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';
import { useRoleProtection } from '@/hooks/useRoleProtection';
import { getUserAttempts, fetchQuizzes, AttemptSummary, Quiz } from '@/lib/api';
import { BookOpen, Clock, TrendingUp, Award, History, Play, Star, Target } from 'lucide-react';
import Link from 'next/link';

function UserDashboardContent() {
  const router = useRouter();
  const { user, isAuthenticated } = useAuth();
  const { isLoading: authLoading, isAuthorized } = useRoleProtection({ 
    requiredRole: ['user', 'creator'],
    redirectUrl: '/access-denied'
  });
  
  const [attempts, setAttempts] = useState<AttemptSummary[]>([]);
  const [quizzes, setQuizzes] = useState<Quiz[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [stats, setStats] = useState({
    totalAttempts: 0,
    averageScore: 0,
    completedQuizzes: 0,
    bestScore: 0,
  });

  useEffect(() => {
    if (!authLoading && isAuthorized) {
      loadDashboardData();
    }
  }, [authLoading, isAuthorized]);

  // Redirect if creator role (should use /creator dashboard)
  useEffect(() => {
    if (!authLoading && user && user.role === 'creator') {
      router.push('/creator');
    }
  }, [user, authLoading, router]);

  const loadDashboardData = async () => {
    try {
      const [attemptsData, quizzesData] = await Promise.all([
        getUserAttempts(0, 10),
        fetchQuizzes(0, 6),
      ]);
      
      setAttempts(attemptsData);
      setQuizzes(quizzesData);
      
      // Calculate stats
      const completedAttempts = attemptsData.filter(a => a.submitted_at);
      const avgScore = completedAttempts.length > 0
        ? Math.round(completedAttempts.reduce((sum, a) => sum + (a.score || 0), 0) / completedAttempts.length)
        : 0;
      const bestScore = completedAttempts.length > 0
        ? Math.max(...completedAttempts.map(a => a.score || 0))
        : 0;
      
      setStats({
        totalAttempts: attemptsData.length,
        averageScore: avgScore,
        completedQuizzes: completedAttempts.length,
        bestScore,
      });
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  if (authLoading || isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-50 dark:bg-gray-900">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600 dark:text-gray-400">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  if (!isAuthorized) {
    return null;
  }

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-600 dark:text-green-400';
    if (score >= 60) return 'text-blue-600 dark:text-blue-400';
    if (score >= 40) return 'text-yellow-600 dark:text-yellow-400';
    return 'text-red-600 dark:text-red-400';
  };

  const getScoreBarColor = (score: number) => {
    if (score >= 80) return 'bg-green-500';
    if (score >= 60) return 'bg-blue-500';
    if (score >= 40) return 'bg-yellow-500';
    return 'bg-red-500';
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      {/* Top Bar */}
      <header className="bg-white dark:bg-gray-800 shadow-sm border-b border-gray-200 dark:border-gray-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">
                Welcome back, {user?.username}! 👋
              </h1>
              <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
                Ready to continue your learning journey?
              </p>
            </div>
            <Link
              href="/"
              className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              <Play className="w-4 h-4" />
              <span className="hidden sm:inline">Browse Quizzes</span>
            </Link>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Grid */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-blue-100 dark:bg-blue-900/20 rounded-lg flex items-center justify-center">
                <History className="w-5 h-5 text-blue-600 dark:text-blue-400" />
              </div>
            </div>
            <div className="text-2xl font-bold text-gray-900 dark:text-gray-100">{stats.totalAttempts}</div>
            <div className="text-sm text-gray-500 dark:text-gray-400">Total Attempts</div>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-green-100 dark:bg-green-900/20 rounded-lg flex items-center justify-center">
                <Award className="w-5 h-5 text-green-600 dark:text-green-400" />
              </div>
            </div>
            <div className="text-2xl font-bold text-gray-900 dark:text-gray-100">{stats.completedQuizzes}</div>
            <div className="text-sm text-gray-500 dark:text-gray-400">Quizzes Completed</div>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-purple-100 dark:bg-purple-900/20 rounded-lg flex items-center justify-center">
                <TrendingUp className="w-5 h-5 text-purple-600 dark:text-purple-400" />
              </div>
            </div>
            <div className={`text-2xl font-bold ${getScoreColor(stats.averageScore)}`}>{stats.averageScore}%</div>
            <div className="text-sm text-gray-500 dark:text-gray-400">Average Score</div>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-yellow-100 dark:bg-yellow-900/20 rounded-lg flex items-center justify-center">
                <Star className="w-5 h-5 text-yellow-600 dark:text-yellow-400" />
              </div>
            </div>
            <div className={`text-2xl font-bold ${getScoreColor(stats.bestScore)}`}>{stats.bestScore}%</div>
            <div className="text-sm text-gray-500 dark:text-gray-400">Best Score</div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Recent Attempts */}
          <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 overflow-hidden">
            <div className="p-6 border-b border-gray-100 dark:border-gray-700">
              <div className="flex items-center justify-between">
                <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100 flex items-center gap-2">
                  <Clock className="w-5 h-5 text-blue-600 dark:text-blue-400" />
                  Recent Attempts
                </h2>
                <Link
                  href="/attempts"
                  className="text-sm text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300"
                >
                  View All →
                </Link>
              </div>
            </div>
            <div className="p-6">
              {attempts.length === 0 ? (
                <div className="text-center py-8">
                  <div className="text-5xl mb-4">📝</div>
                  <p className="text-gray-500 dark:text-gray-400 mb-4">No attempts yet</p>
                  <Link
                    href="/"
                    className="inline-block px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
                  >
                    Take Your First Quiz
                  </Link>
                </div>
              ) : (
                <div className="space-y-4">
                  {attempts.slice(0, 5).map((attempt) => (
                    <div
                      key={attempt.id}
                      className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-700 rounded-lg"
                    >
                      <div className="flex-1">
                        <h3 className="font-medium text-gray-900 dark:text-gray-100">{attempt.quiz_title}</h3>
                        <p className="text-sm text-gray-500 dark:text-gray-400">
                          {attempt.submitted_at
                            ? new Date(attempt.submitted_at).toLocaleDateString()
                            : 'In progress'}
                        </p>
                      </div>
                      <div className="text-right">
                        <div className={`text-lg font-bold ${getScoreColor(attempt.score)}`}>
                          {attempt.score}%
                        </div>
                        <div className="w-20 bg-gray-200 dark:bg-gray-600 rounded-full h-2 mt-1">
                          <div
                            className={`h-2 rounded-full ${getScoreBarColor(attempt.score)}`}
                            style={{ width: `${attempt.score}%` }}
                          />
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Continue Learning / Recommended Quizzes */}
          <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 overflow-hidden">
            <div className="p-6 border-b border-gray-100 dark:border-gray-700">
              <div className="flex items-center justify-between">
                <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100 flex items-center gap-2">
                  <BookOpen className="w-5 h-5 text-green-600 dark:text-green-400" />
                  Available Quizzes
                </h2>
                <Link
                  href="/"
                  className="text-sm text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300"
                >
                  View All →
                </Link>
              </div>
            </div>
            <div className="p-6">
              {quizzes.length === 0 ? (
                <div className="text-center py-8">
                  <div className="text-5xl mb-4">🎯</div>
                  <p className="text-gray-500 dark:text-gray-400">No quizzes available</p>
                </div>
              ) : (
                <div className="space-y-4">
                  {quizzes.map((quiz) => (
                    <Link
                      key={quiz.id}
                      href={`/quizzes/${quiz.id}`}
                      className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-700 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-600 transition-colors group"
                    >
                      <div className="flex items-center gap-3 flex-1">
                        <div className="w-10 h-10 bg-blue-100 dark:bg-blue-900/20 rounded-lg flex items-center justify-center">
                          <BookOpen className="w-5 h-5 text-blue-600 dark:text-blue-400" />
                        </div>
                        <div>
                          <h3 className="font-medium text-gray-900 dark:text-gray-100 group-hover:text-blue-600 dark:group-hover:text-blue-400 transition-colors">
                            {quiz.title}
                          </h3>
                          <p className="text-sm text-gray-500 dark:text-gray-400 line-clamp-1">
                            {quiz.description || 'No description'}
                          </p>
                        </div>
                      </div>
                      <div className="flex items-center gap-2 text-blue-600 dark:text-blue-400">
                        <span className="text-sm font-medium">Start</span>
                        <Play className="w-4 h-4" />
                      </div>
                    </Link>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="mt-8 bg-linear-to-r from-blue-600 to-blue-700 rounded-xl p-8 text-white">
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
            <div>
              <h2 className="text-2xl font-bold mb-2">Ready to test your knowledge?</h2>
              <p className="text-blue-100">Browse all available quizzes and start learning today</p>
            </div>
            <Link
              href="/"
              className="flex items-center gap-2 px-6 py-3 bg-white text-blue-600 rounded-lg hover:bg-blue-50 transition-colors font-semibold"
            >
              <Target className="w-5 h-5" />
              Browse All Quizzes
            </Link>
          </div>
        </div>

        {/* Creator Promotion */}
        {user?.role === 'user' && (
          <div className="mt-8 bg-linear-to-r from-purple-600 to-purple-700 rounded-xl p-8 text-white">
            <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
              <div className="flex items-center gap-4">
                <div className="w-16 h-16 bg-white/20 rounded-xl flex items-center justify-center">
                  <BookOpen className="w-8 h-8 text-white" />
                </div>
                <div>
                  <h2 className="text-2xl font-bold mb-2">Want to Create Your Own Quizzes?</h2>
                  <p className="text-purple-100">Become a creator and start generating AI-powered quizzes for your students</p>
                </div>
              </div>
              <Link
                href="/user/become-creator"
                className="flex items-center gap-2 px-6 py-3 bg-white text-purple-600 rounded-lg hover:bg-purple-50 transition-colors font-semibold shadow-lg"
              >
                <Star className="w-5 h-5" />
                Become a Creator
              </Link>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

export default function UserDashboardPage() {
  return <UserDashboardContent />;
}
