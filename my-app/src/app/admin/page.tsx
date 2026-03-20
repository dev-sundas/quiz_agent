'use client';

import React, { useEffect, useState } from 'react';
import AdminLayout from '@/components/AdminLayout';
import { AdminProvider, useAdmin } from '@/contexts/AdminContext';

import { useRouter } from 'next/navigation';
import { useRoleProtection } from '@/hooks/useRoleProtection';
import AccessDenied from '@/components/AccessDenied';
import { getAdminStats, getRecentActivity, AdminStats, RecentActivity } from '@/lib/api';
import {
  Users,
  BookOpen,
  CheckCircle,
  Activity,
  UserPlus,
  FileText,
  PartyPopper,
  Star,
  Plus,
} from 'lucide-react';

function AdminDashboardContent() {
  const router = useRouter();
  const [stats, setStats] = useState<AdminStats | null>(null);
  const [activity, setActivity] = useState<RecentActivity[]>([]);
  const [loading, setLoading] = useState(true);

  // Use role protection hook
  const { isLoading, isAuthorized } = useRoleProtection({ requiredRole: 'admin' });

  useEffect(() => {
    if (!isLoading && isAuthorized) {
      loadData();
    }
  }, [isLoading, isAuthorized]);

  const loadData = async () => {
    try {
      const [statsData, activityData] = await Promise.all([
        getAdminStats(),
        getRecentActivity(5),
      ]);
      setStats(statsData);
      setActivity(activityData);
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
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
    return null; // Will redirect via hook
  }

  const statCards = [
    {
      title: 'Total Users',
      value: stats?.total_users || 0,
      icon: Users,
      change: stats?.new_users_today ? `+${stats.new_users_today} today` : '0 today',
      changeType: 'positive',
    },
    {
      title: 'Total Quizzes',
      value: stats?.total_quizzes || 0,
      icon: BookOpen,
      change: stats?.quizzes_created_today ? `+${stats.quizzes_created_today} today` : '0 today',
      changeType: 'positive',
    },
    {
      title: 'Total Attempts',
      value: stats?.total_attempts || 0,
      icon: CheckCircle,
      change: stats?.attempts_today ? `+${stats.attempts_today} today` : '0 today',
      changeType: 'positive',
    },
    {
      title: 'Active Users',
      value: stats?.active_users || 0,
      icon: Activity,
      change: 'Last 7 days',
      changeType: 'positive',
    },
  ];

  const getActivityIcon = (type: string) => {
    switch (type) {
      case 'user_registered':
        return UserPlus;
      case 'quiz_created':
        return BookOpen;
      case 'attempt_started':
        return PartyPopper;
      default:
        return Star;
    }
  };

  const formatTimeAgo = (timeString: string) => {
    const time = new Date(timeString);
    const now = new Date();
    const diffMs = now.getTime() - time.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMins / 60);
    const diffDays = Math.floor(diffHours / 24);

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins} minute${diffMins > 1 ? 's' : ''} ago`;
    if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`;
    return `${diffDays} day${diffDays > 1 ? 's' : ''} ago`;
  };

  return (
    <div>
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-2">Dashboard</h1>
        <p className="text-gray-600 dark:text-gray-400">
          Welcome to the admin dashboard. Here's what's happening today.
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {statCards.map((stat) => (
          <div
            key={stat.title}
            className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700"
          >
            <div className="flex items-center justify-between mb-4">
              <div className="w-12 h-12 bg-blue-100 dark:bg-blue-900/20 rounded-lg flex items-center justify-center">
                <stat.icon className="w-6 h-6 text-blue-600 dark:text-blue-400" />
              </div>
              <span
                className={`text-sm font-medium ${
                  stat.changeType === 'positive'
                    ? 'text-green-600 dark:text-green-400'
                    : 'text-gray-500 dark:text-gray-400'
                }`}
              >
                {stat.change}
              </span>
            </div>
            <div className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-1">
              {stat.value.toLocaleString()}
            </div>
            <div className="text-sm text-gray-500 dark:text-gray-400">{stat.title}</div>
          </div>
        ))}
      </div>

      {/* Recent Activity & Quick Actions */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Activity */}
        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
          <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100 mb-4">
            Recent Activity
          </h2>
          <div className="space-y-4">
            {activity.length > 0 ? (
              activity.map((item, index) => {
                const IconComponent = getActivityIcon(item.type);
                return (
                  <div key={index} className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-gray-100 dark:bg-gray-700 rounded-lg flex items-center justify-center">
                      <IconComponent className="w-5 h-5 text-gray-600 dark:text-gray-400" />
                    </div>
                    <div className="flex-1">
                      <p className="text-sm font-medium text-gray-900 dark:text-gray-100">
                        {item.title}
                      </p>
                      <p className="text-xs text-gray-500 dark:text-gray-400">
                        {formatTimeAgo(item.time)}
                      </p>
                    </div>
                  </div>
                );
              })
            ) : (
              <p className="text-gray-500 dark:text-gray-400 text-center py-4">
                No recent activity
              </p>
            )}
          </div>
        </div>

        {/* Quick Actions */}
        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
          <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100 mb-4">
            Quick Actions
          </h2>
          <div className="grid grid-cols-2 gap-4">
            {[
              { name: 'Create Quiz', icon: Plus, href: '/admin/generate' },
              { name: 'View Users', icon: Users, href: '/admin/users' },
              { name: 'Analytics', icon: Activity, href: '/admin/analytics' },
              { name: 'Settings', icon: FileText, href: '/admin/settings' },
            ].map((action) => (
              <a
                key={action.name}
                href={action.href}
                className="flex flex-col items-center justify-center p-4 bg-gray-50 dark:bg-gray-700 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-600 transition-colors"
              >
                <action.icon className="w-8 h-8 text-blue-600 dark:text-blue-400 mb-2" />
                <div className="text-sm font-medium text-gray-900 dark:text-gray-100">
                  {action.name}
                </div>
              </a>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

function AdminDashboard() {
  return (
    
      <AdminLayout>
        <AdminDashboardContent />
      </AdminLayout>
    
  );
}

export default AdminDashboard;
