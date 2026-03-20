'use client';

import React, { useState, useEffect } from 'react';
import AdminLayout from '@/components/AdminLayout';
import { useRoleProtection } from '@/hooks/useRoleProtection';
import { getAdminStats, getAttemptsByDay, getScoresByDay, getUserActivity, getTopQuizzes, getEngagementMetrics, getTokenUsage, getCostSummary, getDailyUsage } from '@/lib/api';
import { BarChart3, TrendingUp, Users, Activity, Award, Clock, Target, Zap, Coins, DollarSign, PieChart, Database } from 'lucide-react';

interface QuizStat {
  id: number;
  title: string;
  attempts: number;
  avgScore: number;
}

interface DayStat {
  day: string;
  date: string;
  count?: number;
  avg_score?: number;
  users?: number;
}

function AnalyticsContent() {
  const [stats, setStats] = useState<any>(null);
  const [attemptsData, setAttemptsData] = useState<DayStat[]>([]);
  const [scoresData, setScoresData] = useState<DayStat[]>([]);
  const [activityData, setActivityData] = useState<DayStat[]>([]);
  const [topQuizzes, setTopQuizzes] = useState<QuizStat[]>([]);
  const [engagement, setEngagement] = useState<any>(null);
  const [tokenUsage, setTokenUsage] = useState<any>(null);
  const [costSummary, setCostSummary] = useState<any>(null);
  const [dailyUsage, setDailyUsage] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const { isLoading, isAuthorized } = useRoleProtection({ requiredRole: 'admin' });

  useEffect(() => {
    if (!isLoading && isAuthorized) {
      loadAnalytics();
    }
  }, [isLoading, isAuthorized]);

  const loadAnalytics = async () => {
    try {
      const [statsData, attempts, scores, activity, quizzes, engagementData, tokenData, costData, dailyData] = await Promise.all([
        getAdminStats(),
        getAttemptsByDay(7),
        getScoresByDay(7),
        getUserActivity(7),
        getTopQuizzes(5),
        getEngagementMetrics(),
        getTokenUsage(30),
        getCostSummary(30),
        getDailyUsage(30),
      ]);
      
      console.log('📊 Analytics Data Loaded:');
      console.log('  Token Usage:', tokenData);
      console.log('  Cost Summary:', costData);
      console.log('  Daily Usage:', dailyData);
      console.log('  Stats:', statsData);
      
      setStats(statsData);
      setAttemptsData(attempts);
      setScoresData(scores);
      setActivityData(activity);
      setTopQuizzes(quizzes);
      setEngagement(engagementData);
      setTokenUsage(tokenData);
      setCostSummary(costData);
      setDailyUsage(dailyData);
    } catch (error) {
      console.error('Failed to load analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  if (isLoading || loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600 dark:text-gray-400">Loading...</p>
        </div>
      </div>
    );
  }

  if (!isAuthorized) {
    return null;
  }

  const maxAttempts = attemptsData.length > 0 ? Math.max(...attemptsData.map(d => d.count || 0)) : 100;
  const maxUsers = activityData.length > 0 ? Math.max(...activityData.map(d => d.users || 0)) : 100;
  const maxDailyTokens = dailyUsage.length > 0 ? Math.max(...dailyUsage.map(d => d.total_tokens || 0)) : 1000;
  
  console.log('📊 Chart Data:', {
    dailyUsageLength: dailyUsage.length,
    maxDailyTokens,
    dailyUsage,
    tokenUsageHasData: !!tokenUsage?.by_operation,
    tokenUsageHasModel: !!tokenUsage?.by_model,
  });

  return (
    <div>
      {/* Header */}
      <div className="mb-8">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-2">Analytics Dashboard</h1>
            <p className="text-gray-600 dark:text-gray-400">Track quiz performance and user engagement</p>
          </div>
          <select className="px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent">
            <option value="7d">Last 7 Days</option>
            <option value="30d">Last 30 Days</option>
            <option value="90d">Last 90 Days</option>
            <option value="1y">Last Year</option>
          </select>
        </div>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
          <div className="flex items-center justify-between mb-4">
            <div className="w-12 h-12 bg-blue-100 dark:bg-blue-900/20 rounded-lg flex items-center justify-center"><Users className="w-6 h-6 text-blue-600 dark:text-blue-400" /></div>
          </div>
          <div className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-1">{stats?.total_users || 0}</div>
          <div className="text-sm text-gray-500 dark:text-gray-400">Total Users</div>
          <div className="text-xs text-green-600 dark:text-green-400 mt-2">+{stats?.new_users_today || 0} today</div>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
          <div className="flex items-center justify-between mb-4">
            <div className="w-12 h-12 bg-blue-100 dark:bg-blue-900/20 rounded-lg flex items-center justify-center"><BarChart3 className="w-6 h-6 text-blue-600 dark:text-blue-400" /></div>
          </div>
          <div className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-1">{stats?.total_quizzes || 0}</div>
          <div className="text-sm text-gray-500 dark:text-gray-400">Total Quizzes</div>
          <div className="text-xs text-green-600 dark:text-green-400 mt-2">+{stats?.quizzes_created_today || 0} today</div>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
          <div className="flex items-center justify-between mb-4">
            <div className="w-12 h-12 bg-blue-100 dark:bg-blue-900/20 rounded-lg flex items-center justify-center"><Activity className="w-6 h-6 text-blue-600 dark:text-blue-400" /></div>
          </div>
          <div className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-1">{stats?.total_attempts || 0}</div>
          <div className="text-sm text-gray-500 dark:text-gray-400">Total Attempts</div>
          <div className="text-xs text-green-600 dark:text-green-400 mt-2">+{stats?.attempts_today || 0} today</div>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
          <div className="flex items-center justify-between mb-4">
            <div className="w-12 h-12 bg-blue-100 dark:bg-blue-900/20 rounded-lg flex items-center justify-center"><Award className="w-6 h-6 text-blue-600 dark:text-blue-400" /></div>
          </div>
          <div className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-1">{stats?.average_score || 0}%</div>
          <div className="text-sm text-gray-500 dark:text-gray-400">Average Score</div>
          <div className="text-xs text-gray-500 dark:text-gray-400 mt-2">Across all quizzes</div>
        </div>
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {/* Quiz Completions Chart */}
        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
          <div className="flex items-center gap-2 mb-6 min-h-9">
            <Zap className="w-5 h-5 text-blue-600 dark:text-blue-400 shrink-0" />
            <h2 className="text-lg font-semibold text-gray-900 dark:text-gray-100">Quiz Completions</h2>
          </div>
          {attemptsData.length === 0 ? (
            <div className="h-64 flex items-center justify-center text-gray-500 dark:text-gray-400">
              <div className="text-center">
                <Activity className="w-12 h-12 mx-auto mb-2 opacity-50" />
                <p>No quiz completions in the last 7 days</p>
              </div>
            </div>
          ) : (
            <div className="relative h-72 flex items-end justify-between gap-2 pb-8 pt-8">
              {/* Y-axis labels */}
              <div className="absolute left-0 top-8 bottom-8 w-10 flex flex-col justify-between text-xs text-gray-500 dark:text-gray-400">
                <span>{maxAttempts}</span>
                <span>{Math.round(maxAttempts / 2)}</span>
                <span>0</span>
              </div>
              
              {/* Bars */}
              <div className="flex-1 flex items-end justify-between gap-2 ml-8">
                {attemptsData.map((day, index) => {
                  const percentage = ((day.count || 0) / maxAttempts) * 100;
                  const height = Math.max(percentage, 2);
                  
                  return (
                    <div key={index} className="flex-1 flex flex-col items-center gap-2">
                      <div className="relative w-full flex items-end" style={{ height: '240px' }}>
                        <div 
                          className="w-full bg-linear-to-t from-blue-600 to-blue-400 rounded-t-lg transition-all hover:from-blue-700 hover:to-blue-500 cursor-pointer shadow-lg" 
                          style={{ height: `${height}%`, minHeight: '4px' }} 
                          title={`${day.count} completions`}
                        />
                      </div>
                      <span className="text-xs text-gray-500 dark:text-gray-400 whitespace-nowrap">{day.day}</span>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>

        {/* Average Scores Chart */}
        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
          <div className="flex items-center gap-2 mb-6 min-h-9">
            <TrendingUp className="w-5 h-5 text-green-600 dark:text-green-400 shrink-0" />
            <h2 className="text-lg font-semibold text-gray-900 dark:text-gray-100">Average Scores Trend</h2>
          </div>
          {scoresData.length === 0 ? (
            <div className="h-64 flex items-center justify-center text-gray-500 dark:text-gray-400">
              <div className="text-center">
                <TrendingUp className="w-12 h-12 mx-auto mb-2 opacity-50" />
                <p>No score data in the last 7 days</p>
              </div>
            </div>
          ) : (
            <div className="relative h-72 flex items-end justify-between gap-2 pb-8 pt-8">
              {/* Y-axis labels */}
              <div className="absolute left-0 top-8 bottom-8 w-10 flex flex-col justify-between text-xs text-gray-500 dark:text-gray-400">
                <span>100%</span>
                <span>50%</span>
                <span>0%</span>
              </div>
              
              {/* Bars */}
              <div className="flex-1 flex items-end justify-between gap-2 ml-8">
                {scoresData.map((day, index) => {
                  const percentage = (day.avg_score || 0);
                  const height = Math.max(percentage * 2.4, 2);
                  
                  return (
                    <div key={index} className="flex-1 flex flex-col items-center gap-2">
                      <div className="relative w-full flex items-end" style={{ height: '240px' }}>
                        <div 
                          className="w-full bg-linear-to-t from-green-600 to-green-400 rounded-t-lg transition-all hover:from-green-700 hover:to-green-500 cursor-pointer shadow-lg" 
                          style={{ height: `${height}%`, minHeight: '4px' }} 
                          title={`Average: ${day.avg_score}%`}
                        />
                        <span className="absolute -top-6 left-1/2 -translate-x-1/2 text-xs font-bold text-green-700 dark:text-green-300">{day.avg_score}%</span>
                      </div>
                      <span className="text-xs text-gray-500 dark:text-gray-400 whitespace-nowrap">{day.day}</span>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* User Activity Chart */}
      <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700 mb-8">
        <div className="flex items-center gap-2 mb-6 min-h-9">
          <Users className="w-5 h-5 text-purple-600 dark:text-purple-400 shrink-0" />
          <h2 className="text-lg font-semibold text-gray-900 dark:text-gray-100">User Activity (Last 7 Days)</h2>
        </div>
        {activityData.length === 0 ? (
          <div className="h-64 flex items-center justify-center text-gray-500 dark:text-gray-400">
            <div className="text-center">
              <Users className="w-12 h-12 mx-auto mb-2 opacity-50" />
              <p>No user activity in the last 7 days</p>
            </div>
          </div>
        ) : (
          <div className="relative h-72 flex items-end justify-between gap-2 pb-8 pt-8">
            {/* Y-axis labels */}
            <div className="absolute left-0 top-8 bottom-8 w-10 flex flex-col justify-between text-xs text-gray-500 dark:text-gray-400">
              <span>{maxUsers}</span>
              <span>{Math.round(maxUsers / 2)}</span>
              <span>0</span>
            </div>
            
            {/* Bars */}
            <div className="flex-1 flex items-end justify-between gap-2 ml-8">
              {activityData.map((day, index) => {
                const percentage = ((day.users || 0) / maxUsers) * 100;
                const height = Math.max(percentage, 2);
                
                return (
                  <div key={index} className="flex-1 flex flex-col items-center gap-2">
                    <div className="relative w-full flex items-end" style={{ height: '240px' }}>
                      <div 
                        className="w-full bg-linear-to-t from-purple-600 to-purple-400 rounded-t-lg transition-all hover:from-purple-700 hover:to-purple-500 cursor-pointer shadow-lg" 
                        style={{ height: `${height}%`, minHeight: '4px' }} 
                        title={`${day.users} active users`}
                      />
                    </div>
                    <span className="text-xs text-gray-500 dark:text-gray-400 whitespace-nowrap">{day.day}</span>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>

      {/* Top Performing Quizzes Table */}
      <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
        <div className="flex items-center gap-2 mb-6">
          <Target className="w-5 h-5 text-orange-600 dark:text-orange-400" />
          <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100">Top Performing Quizzes</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 dark:bg-gray-700">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">Rank</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">Quiz Name</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">Total Attempts</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">Average Score</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">Performance</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
              {topQuizzes.map((quiz, index) => (
                <tr key={index} className="hover:bg-gray-50 dark:hover:bg-gray-700/50">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className={`w-8 h-8 rounded-full flex items-center justify-center font-semibold text-sm ${index === 0 ? 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/20 dark:text-yellow-400' : index === 1 ? 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-300' : index === 2 ? 'bg-orange-100 text-orange-800 dark:bg-orange-900/20 dark:text-orange-400' : 'bg-blue-100 text-blue-800 dark:bg-blue-900/20 dark:text-blue-400'}`}>{index + 1}</div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap"><span className="text-sm font-medium text-gray-900 dark:text-gray-100">{quiz.title}</span></td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 dark:text-gray-100">{quiz.attempts.toLocaleString()}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 dark:text-gray-100">{quiz.avgScore}%</td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="w-32 bg-gray-200 dark:bg-gray-600 rounded-full h-2">
                      <div className={`h-2 rounded-full ${quiz.avgScore >= 80 ? 'bg-green-500' : quiz.avgScore >= 70 ? 'bg-blue-500' : quiz.avgScore >= 60 ? 'bg-yellow-500' : 'bg-red-500'}`} style={{ width: `${quiz.avgScore}%` }} />
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Additional Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-8">
        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
          <div className="flex items-center gap-3 mb-4">
            <Clock className="w-6 h-6 text-blue-600 dark:text-blue-400" />
            <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100">Engagement Rate</h3>
          </div>
          <div className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-2">{engagement?.engagement_rate || 0}%</div>
          <p className="text-sm text-gray-500 dark:text-gray-400">Users who complete at least one quiz</p>
          <div className="mt-4 w-full bg-gray-200 dark:bg-gray-600 rounded-full h-2">
            <div className="bg-blue-600 h-2 rounded-full" style={{ width: `${engagement?.engagement_rate || 0}%` }} />
          </div>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
          <div className="flex items-center gap-3 mb-4">
            <Award className="w-6 h-6 text-green-600 dark:text-green-400" />
            <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100">Completion Rate</h3>
          </div>
          <div className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-2">{engagement?.completion_rate || 0}%</div>
          <p className="text-sm text-gray-500 dark:text-gray-400">Quizzes completed vs started</p>
          <div className="mt-4 w-full bg-gray-200 dark:bg-gray-600 rounded-full h-2">
            <div className="bg-green-600 h-2 rounded-full" style={{ width: `${engagement?.completion_rate || 0}%` }} />
          </div>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
          <div className="flex items-center gap-3 mb-4">
            <Target className="w-6 h-6 text-purple-600 dark:text-purple-400" />
            <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100">Avg. Time per Quiz</h3>
          </div>
          <div className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-2">{engagement?.avg_time_minutes || 0}m {engagement?.avg_time_seconds || 0}s</div>
          <p className="text-sm text-gray-500 dark:text-gray-400">Average time to complete a quiz</p>
          <div className="mt-4 flex items-center gap-2">
            <div className="flex-1 bg-gray-200 dark:bg-gray-600 rounded-full h-2">
              <div className="bg-purple-600 h-2 rounded-full" style={{ width: '75%' }} />
            </div>
          </div>
        </div>
      </div>

      {/* Token Usage & Cost Section */}
      <div className="mt-12">
        <div className="flex items-center gap-3 mb-6">
          <Database className="w-6 h-6 text-cyan-600 dark:text-cyan-400" />
          <h2 className="text-2xl font-bold text-gray-900 dark:text-gray-100">Token Usage & Cost Analytics</h2>
        </div>

        {/* Token & Cost Summary Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center justify-between mb-4">
              <div className="w-12 h-12 bg-cyan-100 dark:bg-cyan-900/20 rounded-lg flex items-center justify-center">
                <Database className="w-6 h-6 text-cyan-600 dark:text-cyan-400" />
              </div>
            </div>
            <div className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-1">
              {tokenUsage?.total_tokens?.toLocaleString() || 0}
            </div>
            <div className="text-sm text-gray-500 dark:text-gray-400">Total Tokens (30d)</div>
            <div className="text-xs text-gray-500 dark:text-gray-400 mt-2">
              Prompt: {tokenUsage?.prompt_tokens?.toLocaleString() || 0} | Completion: {tokenUsage?.completion_tokens?.toLocaleString() || 0}
            </div>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center justify-between mb-4">
              <div className="w-12 h-12 bg-green-100 dark:bg-green-900/20 rounded-lg flex items-center justify-center">
                <DollarSign className="w-6 h-6 text-green-600 dark:text-green-400" />
              </div>
            </div>
            <div className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-1">
              ${costSummary?.total_cost?.toFixed(4) || '0.0000'}
            </div>
            <div className="text-sm text-gray-500 dark:text-gray-400">Total Cost (30d)</div>
            <div className="text-xs text-gray-500 dark:text-gray-400 mt-2">
              Daily avg: ${costSummary?.daily_average?.toFixed(4) || '0.0000'}
            </div>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center justify-between mb-4">
              <div className="w-12 h-12 bg-purple-100 dark:bg-purple-900/20 rounded-lg flex items-center justify-center">
                <PieChart className="w-6 h-6 text-purple-600 dark:text-purple-400" />
              </div>
            </div>
            <div className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-1">
              {tokenUsage?.request_count?.toLocaleString() || 0}
            </div>
            <div className="text-sm text-gray-500 dark:text-gray-400">API Requests (30d)</div>
            <div className="text-xs text-gray-500 dark:text-gray-400 mt-2">
              {tokenUsage?.by_operation ? Object.keys(tokenUsage.by_operation).length : 0} operation types
            </div>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center justify-between mb-4">
              <div className="w-12 h-12 bg-orange-100 dark:bg-orange-900/20 rounded-lg flex items-center justify-center">
                <TrendingUp className="w-6 h-6 text-orange-600 dark:text-orange-400" />
              </div>
            </div>
            <div className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-1">
              ${costSummary?.monthly_projection?.toFixed(4) || '0.0000'}
            </div>
            <div className="text-sm text-gray-500 dark:text-gray-400">Monthly Projection</div>
            <div className="text-xs text-gray-500 dark:text-gray-400 mt-2">
              Based on current usage
            </div>
          </div>
        </div>

        {/* Daily Token Usage Chart */}
        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700 mb-8">
          <div className="flex items-center gap-2 mb-6 min-h-9">
            <BarChart3 className="w-5 h-5 text-cyan-600 dark:text-cyan-400 shrink-0" />
            <h2 className="text-lg font-semibold text-gray-900 dark:text-gray-100">Daily Token Usage (Last 30 Days)</h2>
          </div>
          {dailyUsage.length === 0 ? (
            <div className="h-64 flex items-center justify-center text-gray-500 dark:text-gray-400">
              <div className="text-center">
                <Database className="w-12 h-12 mx-auto mb-2 opacity-50" />
                <p>No token usage data in the last 30 days</p>
                <p className="text-sm mt-1">Generate a quiz with AI to see data here</p>
              </div>
            </div>
          ) : (
            <div className="relative h-72 flex items-end justify-between gap-2 pb-8 pt-8">
              {/* Y-axis labels */}
              <div className="absolute left-0 top-8 bottom-8 w-12 flex flex-col justify-between text-xs text-gray-500 dark:text-gray-400">
                <span>{Math.round(maxDailyTokens / 1000)}k</span>
                <span>{Math.round(maxDailyTokens / 2 / 1000)}k</span>
                <span>0</span>
              </div>
              
              {/* Bars */}
              <div className="flex-1 flex items-end justify-between gap-2 ml-10">
                {dailyUsage.map((day, index) => {
                  const percentage = ((day.total_tokens || 0) / maxDailyTokens) * 100;
                  const height = Math.max(percentage, 2);
                  console.log(`📊 Bar ${index}: ${day.date}, ${day.total_tokens} tokens, ${percentage.toFixed(1)}% height, showing as ${height.toFixed(1)}%`);
                  
                  return (
                    <div key={index} className="flex-1 flex flex-col items-center gap-2">
                      <div className="relative w-full flex items-end" style={{ height: '240px' }}>
                        <div 
                          className="w-full bg-linear-to-t from-cyan-600 to-cyan-400 rounded-t-lg transition-all hover:from-cyan-700 hover:to-cyan-500 cursor-pointer shadow-lg" 
                          style={{ height: `${height}%`, minHeight: '4px' }} 
                          title={`${day.total_tokens?.toLocaleString()} tokens, $${day.total_cost?.toFixed(4)}`}
                        />
                      </div>
                      <span className="text-xs text-gray-500 dark:text-gray-400 whitespace-nowrap">{new Date(day.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}</span>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>

        {/* Breakdown by Operation */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-2 mb-6">
              <PieChart className="w-5 h-5 text-blue-600 dark:text-blue-400" />
              <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100">Tokens by Operation</h2>
            </div>
            <div className="space-y-4">
              {tokenUsage?.by_operation && Object.entries(tokenUsage.by_operation).map(([op, data]: [string, any]) => (
                <div key={op} className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium text-gray-700 dark:text-gray-300 capitalize">{op}</span>
                    <span className="text-sm text-gray-500 dark:text-gray-400">{data.tokens?.toLocaleString()} tokens</span>
                  </div>
                  <div className="w-full bg-gray-200 dark:bg-gray-600 rounded-full h-3">
                    <div className="bg-blue-600 h-3 rounded-full transition-all" style={{ width: `${(data.tokens / (tokenUsage.total_tokens || 1)) * 100}%` }} />
                  </div>
                  <div className="flex items-center justify-between text-xs text-gray-500 dark:text-gray-400">
                    <span>Cost: ${data.cost?.toFixed(4)}</span>
                    <span>{data.count} requests</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Breakdown by Model */}
          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-2 mb-6">
              <Coins className="w-5 h-5 text-green-600 dark:text-green-400" />
              <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100">Tokens by Model</h2>
            </div>
            <div className="space-y-4">
              {tokenUsage?.by_model && Object.entries(tokenUsage.by_model).map(([model, data]: [string, any]) => (
                <div key={model} className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium text-gray-700 dark:text-gray-300">{model}</span>
                    <span className="text-sm text-gray-500 dark:text-gray-400">{data.tokens?.toLocaleString()} tokens</span>
                  </div>
                  <div className="w-full bg-gray-200 dark:bg-gray-600 rounded-full h-3">
                    <div className="bg-green-600 h-3 rounded-full transition-all" style={{ width: `${(data.tokens / (tokenUsage.total_tokens || 1)) * 100}%` }} />
                  </div>
                  <div className="flex items-center justify-between text-xs text-gray-500 dark:text-gray-400">
                    <span>Cost: ${data.cost?.toFixed(4)}</span>
                    <span>{data.count} requests</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Cost Breakdown */}
        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
          <div className="flex items-center gap-2 mb-6">
            <DollarSign className="w-5 h-5 text-green-600 dark:text-green-400" />
            <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100">Cost Breakdown</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="p-4 bg-gray-50 dark:bg-gray-700 rounded-lg">
              <div className="text-sm text-gray-500 dark:text-gray-400 mb-1">Total Cost (30 days)</div>
              <div className="text-2xl font-bold text-gray-900 dark:text-gray-100">${costSummary?.total_cost?.toFixed(4) || '0.0000'}</div>
            </div>
            <div className="p-4 bg-gray-50 dark:bg-gray-700 rounded-lg">
              <div className="text-sm text-gray-500 dark:text-gray-400 mb-1">Daily Average</div>
              <div className="text-2xl font-bold text-gray-900 dark:text-gray-100">${costSummary?.daily_average?.toFixed(4) || '0.0000'}</div>
            </div>
            <div className="p-4 bg-gray-50 dark:bg-gray-700 rounded-lg">
              <div className="text-sm text-gray-500 dark:text-gray-400 mb-1">Monthly Projection</div>
              <div className="text-2xl font-bold text-gray-900 dark:text-gray-100">${costSummary?.monthly_projection?.toFixed(4) || '0.0000'}</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function AdminAnalyticsPage() {
  return (
    <AdminLayout>
      <AnalyticsContent />
    </AdminLayout>
  );
}
