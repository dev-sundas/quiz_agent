'use client';

import React from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { AlertCircle, Home, LayoutDashboard, History, Info } from 'lucide-react';

interface ActiveAttemptErrorProps {
  quizId: number;
  quizTitle?: string;
  attemptId?: number;
  onRetry?: () => void;
}

export default function ActiveAttemptError({ quizId, quizTitle, attemptId, onRetry }: ActiveAttemptErrorProps) {
  const router = useRouter();

  return (
    <div className="max-w-2xl mx-auto p-6 bg-gray-50 dark:bg-gray-900 min-h-screen flex items-center justify-center">
      <div className="bg-yellow-50 dark:bg-yellow-900/20 border-2 border-yellow-200 dark:border-yellow-800 rounded-xl p-8 w-full">
        <div className="flex items-start gap-4">
          <AlertCircle className="w-12 h-12 text-yellow-600 dark:text-yellow-400 shrink-0" />
          <div className="flex-1">
            <h2 className="text-2xl font-bold text-yellow-800 dark:text-yellow-200 mb-3">
              Quiz Already in Progress
            </h2>

            <p className="text-yellow-700 dark:text-yellow-300 mb-6">
              You have an active attempt for this quiz. You can only have one attempt at a time.
            </p>

            <div className="bg-yellow-100 dark:bg-yellow-900/30 rounded-lg p-4 mb-6">
              <h3 className="font-semibold text-yellow-800 dark:text-yellow-200 mb-3 flex items-center gap-2">
                <Info className="w-5 h-5" />
                What would you like to do?
              </h3>
              <ul className="space-y-3 text-sm text-yellow-700 dark:text-yellow-300">
                <li className="flex items-start gap-3">
                  <span className="font-bold bg-yellow-200 dark:bg-yellow-800 w-6 h-6 rounded-full flex items-center justify-center shrink-0 text-xs">1</span>
                  <div>
                    <span className="font-semibold">Go to My Attempts</span> - Find your in-progress quiz and continue
                  </div>
                </li>
                <li className="flex items-start gap-3">
                  <span className="font-bold bg-yellow-200 dark:bg-yellow-800 w-6 h-6 rounded-full flex items-center justify-center shrink-0 text-xs">2</span>
                  <div>
                    <span className="font-semibold">Submit from My Attempts</span> - Complete and see your results
                  </div>
                </li>
                <li className="flex items-start gap-3">
                  <span className="font-bold bg-yellow-200 dark:bg-yellow-800 w-6 h-6 rounded-full flex items-center justify-center shrink-0 text-xs">3</span>
                  <div>
                    <span className="font-semibold">Wait for expiry</span> - Unfinished attempts auto-expire after 24 hours
                  </div>
                </li>
              </ul>
            </div>

            <div className="flex flex-wrap gap-3 mb-4">
              <Link
                href="/attempts"
                className="flex-1 sm:flex-none px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-semibold transition-colors text-center flex items-center justify-center gap-2"
              >
                <History className="w-5 h-5" />
                Go to My Attempts
              </Link>
            </div>

            <div className="flex flex-wrap gap-3">
              <Link
                href="/user"
                className="px-4 py-2 bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-lg hover:bg-gray-300 dark:hover:bg-gray-600 font-medium transition-colors flex items-center gap-2"
              >
                <LayoutDashboard className="w-4 h-4" />
                Go to Dashboard
              </Link>
              <button
                onClick={() => router.push('/')}
                className="px-4 py-2 bg-transparent border border-gray-300 dark:border-gray-600 text-gray-700 dark:text-gray-300 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 font-medium transition-colors flex items-center gap-2"
              >
                <Home className="w-4 h-4" />
                Back to Home
              </button>
            </div>

            <div className="mt-6 p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg border border-blue-200 dark:border-blue-800">
              <p className="text-xs text-blue-700 dark:text-blue-300 flex items-start gap-2">
                <Info className="w-4 h-4 shrink-0 mt-0.5" />
                <span>
                  <strong>Tip:</strong> Visit the "My Attempts" page to see all your quiz attempts. You can continue incomplete attempts or submit them to see your results.
                </span>
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
