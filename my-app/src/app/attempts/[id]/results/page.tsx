'use client';

import React, { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import { getAttemptDetails, AttemptResult } from '@/lib/api';
import { AuthProvider } from '@/contexts/AuthContext';

function AttemptResultsContent() {
  const params = useParams();
  const router = useRouter();
  const attemptId = parseInt(params.id as string, 10);
  const [attempt, setAttempt] = useState<AttemptResult | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [retryCount, setRetryCount] = useState(0);
  const [isNetworkError, setIsNetworkError] = useState(false);
  const maxRetries = 3;

  useEffect(() => {
    const loadAttempt = async () => {
      try {
        console.log('Loading attempt:', attemptId);
        const data = await getAttemptDetails(attemptId);
        console.log('Attempt loaded:', data);
        setAttempt(data);
        setError(null);
        setIsNetworkError(false);
      } catch (err) {
        console.error('Error loading attempt:', err);
        
        // Check if it's a network error
        const errorMessage = err instanceof Error ? err.message : 'Unknown error';
        const isNetworkErr = errorMessage.includes('Failed to fetch') || 
                            errorMessage.includes('NetworkError') ||
                            errorMessage.includes('network');
        setIsNetworkError(isNetworkErr);
        
        if (isNetworkErr) {
          setError('Unable to connect to the server. Please check if the backend is running.');
        } else if (errorMessage.includes('Not authorized')) {
          setError('You are not authorized to view this attempt.');
        } else if (errorMessage.includes('not found')) {
          setError('This attempt was not found. It may have been deleted.');
        } else {
          // For other errors, assume it's timing issue with submission
          if (retryCount < maxRetries) {
            console.log(`Retrying... (${retryCount + 1}/${maxRetries})`);
            setTimeout(() => {
              setRetryCount(retryCount + 1);
            }, 1000);
            return;
          }
          setError('Failed to load attempt results. The attempt may not be submitted yet.');
        }
      } finally {
        setIsLoading(false);
      }
    };

    loadAttempt();
  }, [attemptId, retryCount]);

  if (isLoading) {
    return (
      <div className="flex justify-center items-center min-h-screen bg-gray-50 dark:bg-gray-900">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600 dark:text-gray-400">
            Loading results... {retryCount > 0 && `(Attempt ${retryCount + 1}/${maxRetries})`}
          </p>
        </div>
      </div>
    );
  }

  if (error || !attempt) {
    return (
      <div className="max-w-4xl mx-auto p-6 bg-gray-50 dark:bg-gray-900 min-h-screen">
        <div className={`rounded-xl p-6 ${
          isNetworkError 
            ? 'bg-orange-50 dark:bg-orange-900/20 border-2 border-orange-200 dark:border-orange-800' 
            : 'bg-red-50 dark:bg-red-900/20 border-2 border-red-200 dark:border-red-800'
        }`}>
          <div className="flex items-start gap-4">
            <div className="text-4xl">
              {isNetworkError ? '📡' : '⚠️'}
            </div>
            <div className="flex-1">
              <h3 className={`text-lg font-bold mb-2 ${
                isNetworkError ? 'text-orange-800 dark:text-orange-200' : 'text-red-800 dark:text-red-200'
              }`}>
                {isNetworkError ? 'Connection Issue' : 'Unable to Load Results'}
              </h3>
              
              <p className={`mb-4 ${
                isNetworkError ? 'text-orange-700 dark:text-orange-300' : 'text-red-700 dark:text-red-300'
              }`}>
                {error}
              </p>
              
              {isNetworkError && (
                <div className="bg-orange-100 dark:bg-orange-900/30 rounded-lg p-3 mb-4">
                  <p className="text-sm text-orange-800 dark:text-orange-200 font-medium mb-2">
                    To fix this, make sure:
                  </p>
                  <ul className="text-sm text-orange-700 dark:text-orange-300 list-disc list-inside space-y-1">
                    <li>The backend server is running at <code className="bg-orange-200 dark:bg-orange-800 px-2 py-1 rounded">http://localhost:8000</code></li>
                    <li>Your internet connection is stable</li>
                    <li>You are logged in to your account</li>
                  </ul>
                </div>
              )}
              
              <div className="flex flex-wrap gap-3">
                <Link 
                  href="/" 
                  className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium transition-colors"
                >
                  ← Back to Home
                </Link>
                {!isNetworkError && (
                  <button
                    onClick={() => {
                      setRetryCount(0);
                      setIsLoading(true);
                    }}
                    className="px-4 py-2 bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-lg hover:bg-gray-300 dark:hover:bg-gray-600 font-medium transition-colors"
                  >
                    🔄 Retry
                  </button>
                )}
                <Link
                  href="/user"
                  className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 font-medium transition-colors"
                >
                  Go to Dashboard
                </Link>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  const scoreFromBackend = attempt.score;
  const correctCount = attempt.questions.filter((q) => q.is_correct).length;
  const totalCount = attempt.questions.length;

  // Calculate actual percentage: (correct / total) * 100
  const calculatedPercentage = totalCount > 0 ? Math.round((correctCount / totalCount) * 100) : 0;
  // Backend returns raw score (count), not percentage, so always use calculated percentage
  const displayPercentage = calculatedPercentage;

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

  const getMotivationalMessage = (percentage: number) => {
    if (percentage === 100) return '🏆 Perfect Score! You\'re a true master!';
    if (percentage >= 90) return '🎉 Excellent work! You mastered this quiz!';
    if (percentage >= 80) return '🌟 Great job! You have a strong understanding!';
    if (percentage >= 70) return '👍 Good job! Keep practicing!';
    if (percentage >= 60) return '📚 Nice work! You\'re on the right track!';
    if (percentage >= 50) return '💡 Keep studying, you\'re making progress!';
    if (percentage >= 40) return '📖 Don\'t give up! Practice makes perfect!';
    return '💪 Keep trying! Every attempt makes you better!';
  };

  return (
    <div className="max-w-4xl mx-auto p-6 bg-gray-50 dark:bg-gray-900 min-h-screen">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-2">{attempt.quiz_title}</h1>
        <p className="text-gray-600 dark:text-gray-400">
          Completed on {attempt.submitted_at ? new Date(attempt.submitted_at).toLocaleString('en-PK', {
            timeZone: 'Asia/Karachi',
            year: 'numeric',
            month: 'numeric',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit',
            hour12: true
          }) : 'N/A'} (PKT)
        </p>
      </div>

      {/* Score Summary */}
      <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6 mb-8 border-t-4 border-blue-500">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100">Score Summary</h2>
            <p className="text-gray-600 dark:text-gray-400 mt-1">
              {correctCount} out of {totalCount} correct
            </p>
          </div>
          <div className={`text-5xl font-bold ${getScoreColor(displayPercentage)}`}>
            {displayPercentage}%
          </div>
        </div>

        {/* Progress Bar */}
        <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-4">
          <div
            className={`h-4 rounded-full transition-all ${getScoreBarColor(displayPercentage)}`}
            style={{ width: `${displayPercentage}%` }}
          />
        </div>

        {/* Message based on score */}
        <div className="mt-4 p-3 rounded-lg bg-blue-50 dark:bg-blue-900/20">
          <p className={`text-center font-medium ${getScoreColor(displayPercentage)}`}>
            {getMotivationalMessage(displayPercentage)}
          </p>
        </div>
      </div>

      {/* Detailed Results */}
      <div className="space-y-6">
        <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100 flex items-center gap-2">
          Detailed Results
        </h2>
        {attempt.questions.map((question, index) => (
          <div
            key={question.id}
            className={`bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6 border-l-4 ${
              question.is_correct ? 'border-green-500' : 'border-red-500'
            }`}
          >
            <div className="flex items-start justify-between mb-4">
              <h3 className="text-lg font-medium text-gray-900 dark:text-gray-100">
                {index + 1}. {question.text}
              </h3>
              <span
                className={`px-3 py-1 text-xs font-semibold rounded-full ${
                  question.is_correct
                    ? 'bg-green-100 text-green-800 dark:bg-green-900/20 dark:text-green-400'
                    : 'bg-red-100 text-red-800 dark:bg-red-900/20 dark:text-red-400'
                }`}
              >
                {question.is_correct ? '✓ Correct' : '✗ Incorrect'}
              </span>
            </div>
            <div className="space-y-2">
              {question.options.map((option) => (
                <div
                  key={option.id}
                  className={`p-3 rounded-lg flex items-center justify-between ${
                    option.is_correct
                      ? 'bg-green-50 dark:bg-green-900/20 border-2 border-green-500'
                      : option.is_selected
                      ? 'bg-red-50 dark:bg-red-900/20 border-2 border-red-500'
                      : 'bg-gray-50 dark:bg-gray-700 border border-gray-200 dark:border-gray-600'
                  }`}
                >
                  <span
                    className={
                      option.is_correct
                        ? 'text-green-800 dark:text-green-400 font-medium'
                        : option.is_selected
                        ? 'text-red-800 dark:text-red-400 font-medium'
                        : 'text-gray-700 dark:text-gray-300'
                    }
                  >
                    {option.text}
                  </span>
                  <div className="flex items-center gap-2">
                    {option.is_correct && (
                      <span className="text-green-600 dark:text-green-400 text-sm font-medium">✓ Correct Answer</span>
                    )}
                    {option.is_selected && !option.is_correct && (
                      <span className="text-red-600 dark:text-red-400 text-sm font-medium">✗ Your Answer</span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>

      {/* Action Buttons */}
      <div className="mt-8 flex flex-col sm:flex-row gap-4">
        <Link
          href="/"
          className="flex-1 text-center px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium transition-colors"
        >
          Back to Home
        </Link>
        <Link
          href="/user"
          className="flex-1 text-center px-6 py-3 bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-lg hover:bg-gray-300 dark:hover:bg-gray-600 font-medium transition-colors"
        >
          Go to Dashboard
        </Link>
      </div>
    </div>
  );
}

export default function AttemptResults() {
  return (
    <AuthProvider>
      <AttemptResultsContent />
    </AuthProvider>
  );
}
