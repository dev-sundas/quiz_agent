'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';
import { useRoleProtection } from '@/hooks/useRoleProtection';
import { fetchQuizzes, Quiz } from '@/lib/api';
import { BookOpen, Plus, Edit, Eye, Trash2, TrendingUp, Users, Clock, Star } from 'lucide-react';
import Link from 'next/link';

function CreatorDashboardContent() {
  const router = useRouter();
  const { user } = useAuth();
  const { isLoading: authLoading, isAuthorized } = useRoleProtection({
    requiredRole: 'creator',
    redirectUrl: '/access-denied'
  });

  const [quizzes, setQuizzes] = useState<Quiz[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [stats, setStats] = useState({
    totalQuizzes: 0,
    totalAttempts: 0,
    avgScore: 0,
    activeQuizzes: 0,
  });

  useEffect(() => {
    if (!authLoading && isAuthorized) {
      loadDashboardData();
    }
  }, [authLoading, isAuthorized]);

  // Redirect if user role (not creator)
  useEffect(() => {
    if (!authLoading && user && user.role === 'user') {
      router.push('/user');
    }
  }, [user, authLoading, router]);

  const loadDashboardData = async () => {
    try {
      const quizzesData = await fetchQuizzes(0, 100);
      setQuizzes(quizzesData);

      // Calculate stats (creator-specific)
      const activeQuizzes = quizzesData.filter(q => q.is_active !== false).length;
      
      setStats({
        totalQuizzes: quizzesData.length,
        totalAttempts: 0, // Would need API endpoint for creator analytics
        avgScore: 0,
        activeQuizzes,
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

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      {/* Top Bar */}
      <header className="bg-white dark:bg-gray-800 shadow-sm border-b border-gray-200 dark:border-gray-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">
                Creator Dashboard 👋
              </h1>
              <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
                Manage your quizzes and track performance
              </p>
            </div>
            <div className="flex items-center gap-3">
              <Link
                href="/user"
                className="flex items-center gap-2 px-4 py-2 bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 rounded-lg hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
              >
                <Eye className="w-4 h-4" />
                <span className="hidden sm:inline">Student View</span>
              </Link>
              <Link
                href="/admin/generate"
                className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
              >
                <Plus className="w-4 h-4" />
                <span className="hidden sm:inline">Create Quiz</span>
              </Link>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Grid */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-blue-100 dark:bg-blue-900/20 rounded-lg flex items-center justify-center">
                <BookOpen className="w-5 h-5 text-blue-600 dark:text-blue-400" />
              </div>
            </div>
            <div className="text-2xl font-bold text-gray-900 dark:text-gray-100">{stats.totalQuizzes}</div>
            <div className="text-sm text-gray-500 dark:text-gray-400">Total Quizzes</div>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-green-100 dark:bg-green-900/20 rounded-lg flex items-center justify-center">
                <Star className="w-5 h-5 text-green-600 dark:text-green-400" />
              </div>
            </div>
            <div className="text-2xl font-bold text-gray-900 dark:text-gray-100">{stats.activeQuizzes}</div>
            <div className="text-sm text-gray-500 dark:text-gray-400">Active Quizzes</div>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-purple-100 dark:bg-purple-900/20 rounded-lg flex items-center justify-center">
                <Users className="w-5 h-5 text-purple-600 dark:text-purple-400" />
              </div>
            </div>
            <div className="text-2xl font-bold text-gray-900 dark:text-gray-100">{stats.totalAttempts}</div>
            <div className="text-sm text-gray-500 dark:text-gray-400">Total Attempts</div>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-yellow-100 dark:bg-yellow-900/20 rounded-lg flex items-center justify-center">
                <TrendingUp className="w-5 h-5 text-yellow-600 dark:text-yellow-400" />
              </div>
            </div>
            <div className="text-2xl font-bold text-gray-900 dark:text-gray-100">{stats.avgScore}%</div>
            <div className="text-sm text-gray-500 dark:text-gray-400">Avg Score</div>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="grid md:grid-cols-3 gap-6 mb-8">
          <Link
            href="/admin/generate"
            className="bg-linear-to-br from-blue-500 to-blue-600 rounded-xl p-6 text-white hover:shadow-lg transition-all"
          >
            <Plus className="w-8 h-8 mb-3" />
            <h3 className="text-lg font-bold mb-1">Create New Quiz</h3>
            <p className="text-blue-100 text-sm">Use AI to generate quizzes instantly</p>
          </Link>

          <Link
            href="/admin/quizzes"
            className="bg-linear-to-br from-purple-500 to-purple-600 rounded-xl p-6 text-white hover:shadow-lg transition-all"
          >
            <Edit className="w-8 h-8 mb-3" />
            <h3 className="text-lg font-bold mb-1">Manage Quizzes</h3>
            <p className="text-purple-100 text-sm">Edit and organize your quizzes</p>
          </Link>

          <Link
            href="/admin/analytics"
            className="bg-linear-to-br from-green-500 to-green-600 rounded-xl p-6 text-white hover:shadow-lg transition-all"
          >
            <TrendingUp className="w-8 h-8 mb-3" />
            <h3 className="text-lg font-bold mb-1">View Analytics</h3>
            <p className="text-green-100 text-sm">Track quiz performance and engagement</p>
          </Link>
        </div>

        {/* Your Quizzes */}
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 overflow-hidden">
          <div className="p-6 border-b border-gray-100 dark:border-gray-700">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100 flex items-center gap-2">
                <BookOpen className="w-5 h-5 text-blue-600 dark:text-blue-400" />
                Your Quizzes
              </h2>
              <Link
                href="/admin/quizzes"
                className="text-sm text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300"
              >
                View All →
              </Link>
            </div>
          </div>
          <div className="p-6">
            {quizzes.length === 0 ? (
              <div className="text-center py-8">
                <div className="text-5xl mb-4">📝</div>
                <p className="text-gray-500 dark:text-gray-400 mb-2">No quizzes yet</p>
                <p className="text-sm text-gray-400 dark:text-gray-500 mb-4">Create your first quiz to get started</p>
                <Link
                  href="/admin/generate"
                  className="inline-block px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
                >
                  Create Quiz with AI
                </Link>
              </div>
            ) : (
              <div className="space-y-4">
                {quizzes.slice(0, 5).map((quiz) => (
                  <div
                    key={quiz.id}
                    className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-700 rounded-lg"
                  >
                    <div className="flex items-center gap-3 flex-1">
                      <div className="w-10 h-10 bg-blue-100 dark:bg-blue-900/20 rounded-lg flex items-center justify-center">
                        <BookOpen className="w-5 h-5 text-blue-600 dark:text-blue-400" />
                      </div>
                      <div>
                        <h3 className="font-medium text-gray-900 dark:text-gray-100">{quiz.title}</h3>
                        <p className="text-sm text-gray-500 dark:text-gray-400 line-clamp-1">
                          {quiz.description || 'No description'}
                        </p>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className={`px-2 py-1 rounded text-xs font-medium ${
                        quiz.is_active !== false
                          ? 'bg-green-100 text-green-800 dark:bg-green-900/20 dark:text-green-400'
                          : 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-400'
                      }`}>
                        {quiz.is_active !== false ? 'Active' : 'Inactive'}
                      </span>
                      <Link
                        href={`/admin/quizzes/${quiz.id}/edit`}
                        className="p-2 text-blue-600 dark:text-blue-400 hover:bg-blue-50 dark:hover:bg-blue-900/20 rounded-lg transition-colors"
                        title="Edit quiz"
                      >
                        <Edit className="w-4 h-4" />
                      </Link>
                      <Link
                        href={`/quizzes/${quiz.id}?preview=true`}
                        className="p-2 text-green-600 dark:text-green-400 hover:bg-green-50 dark:hover:bg-green-900/20 rounded-lg transition-colors"
                        title="Preview quiz (no attempt created)"
                      >
                        <Eye className="w-4 h-4" />
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Creator Tips */}
        <div className="mt-8 bg-linear-to-r from-purple-600 to-purple-700 rounded-xl p-8 text-white">
          <div className="flex items-start gap-4">
            <div className="w-12 h-12 bg-white/20 rounded-xl flex items-center justify-center shrink-0">
              <Star className="w-6 h-6 text-white" />
            </div>
            <div>
              <h2 className="text-xl font-bold mb-2">Creator Tips</h2>
              <ul className="space-y-2 text-purple-100">
                <li className="flex items-start gap-2">
                  <span className="text-purple-200 mt-1">•</span>
                  <span>Use AI generation to create quizzes quickly from topics</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-purple-200 mt-1">•</span>
                  <span>Preview your quizzes before publishing to ensure quality</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-purple-200 mt-1">•</span>
                  <span>Monitor analytics to see how students are performing</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-purple-200 mt-1">•</span>
                  <span>Switch to Student View to experience quizzes as your students do</span>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}

export default function CreatorDashboardPage() {
  return <CreatorDashboardContent />;
}
