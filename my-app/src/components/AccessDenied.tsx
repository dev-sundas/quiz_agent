'use client';

import React from 'react';
import Link from 'next/link';
import { useAuth } from '@/contexts/AuthContext';

interface AccessDeniedProps {
  requiredRole?: string;
  userRole?: string;
}

export default function AccessDenied({ requiredRole, userRole }: AccessDeniedProps) {
  const { user } = useAuth();

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 dark:bg-gray-950 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-md w-full text-center">
        {/* Icon */}
        <div className="text-8xl mb-6">🚫</div>
        
        {/* Title */}
        <h1 className="text-4xl font-bold text-gray-900 dark:text-gray-100 mb-4">
          Access Denied
        </h1>
        
        {/* Message */}
        <p className="text-lg text-gray-600 dark:text-gray-400 mb-8">
          {requiredRole && userRole && userRole !== requiredRole ? (
            <>
              You need <span className="font-semibold text-blue-600 dark:text-blue-400">{requiredRole}</span> role to access this page.
              Your current role is <span className="font-semibold text-red-600 dark:text-red-400">{userRole}</span>.
            </>
          ) : (
            "You don't have permission to access this page."
          )}
        </p>
        
        {/* Actions */}
        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          {user?.role === 'admin' ? (
            <Link
              href="/admin"
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              Go to Admin Panel
            </Link>
          ) : (
            <Link
              href="/"
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              Go to Home
            </Link>
          )}
          
          <Link
            href="/"
            className="px-6 py-3 bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-lg hover:bg-gray-300 dark:hover:bg-gray-600 transition-colors"
          >
            Back to Home
          </Link>
        </div>
      </div>
    </div>
  );
}
