'use client';

import React, { useState, useEffect, useRef } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import Link from 'next/link';
import { useAuth } from '@/contexts/AuthContext';
import { fetchQuiz, startQuizAttempt, submitQuizAttempt, Question, Option, Attempt, QuizWithQuestions } from '@/lib/api';
import ActiveAttemptError from '@/components/ActiveAttemptError';
import { Clock, AlertTriangle, Eye } from 'lucide-react';

interface QuizTakingProps {
  quizId: number;
}

export default function QuizTaking({ quizId }: QuizTakingProps) {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { user, isAuthenticated, isLoading: authLoading } = useAuth();
  const [quiz, setQuiz] = useState<QuizWithQuestions | null>(null);
  const [attempt, setAttempt] = useState<Attempt | null>(null);
  const [selectedAnswers, setSelectedAnswers] = useState<Record<number, number>>({});
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hasStarted, setHasStarted] = useState(false);
  const [isMaxAttemptsError, setIsMaxAttemptsError] = useState(false);
  
  // Preview mode for creators
  const isPreviewMode = searchParams.get('preview') === 'true';
  const [previewAnswers, setPreviewAnswers] = useState<Record<number, { selected: number; correct: number }>>({});
  const [showPreviewResults, setShowPreviewResults] = useState(false);

  // Timer state
  const [timeRemaining, setTimeRemaining] = useState<number | null>(null);
  const [isTimerRunning, setIsTimerRunning] = useState(false);
  const timerRef = useRef<NodeJS.Timeout | null>(null);
  const warningShown = useRef(false);

  // Redirect to login if not authenticated
  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push('/login?redirect=/quizzes/' + quizId);
    }
  }, [isAuthenticated, authLoading, router, quizId]);

  // Redirect creators to /creator after quiz completion (not preview mode)
  useEffect(() => {
    if (!authLoading && user?.role === 'creator' && !isPreviewMode && attempt?.end_time) {
      const timer = setTimeout(() => {
        router.push('/creator');
      }, 3000); // Wait 3 seconds then redirect
      return () => clearTimeout(timer);
    }
  }, [user, authLoading, isPreviewMode, attempt, router]);

  // Initialize timer when quiz with time limit is loaded
  useEffect(() => {
    if (quiz?.time_limit && hasStarted && !timeRemaining && !isPreviewMode) {
      // Convert minutes to seconds
      setTimeRemaining(quiz.time_limit * 60);
      setIsTimerRunning(true);
    }
  }, [quiz, hasStarted, timeRemaining, isPreviewMode]);

  // Timer countdown
  useEffect(() => {
    if (isTimerRunning && timeRemaining !== null && timeRemaining > 0) {
      timerRef.current = setInterval(() => {
        setTimeRemaining((prev) => {
          if (prev === null || prev <= 1) {
            // Time's up! Auto-submit
            handleAutoSubmit();
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    } else if (timeRemaining === 0) {
      setIsTimerRunning(false);
    }

    return () => {
      if (timerRef.current) {
        clearInterval(timerRef.current);
      }
    };
  }, [isTimerRunning, timeRemaining]);

  // Show warning when time is running low (less than 1 minute)
  useEffect(() => {
    if (timeRemaining !== null && timeRemaining <= 60 && timeRemaining > 0 && !warningShown.current) {
      warningShown.current = true;
      alert('⚠️ Warning: You have less than 1 minute remaining!');
    }
  }, [timeRemaining]);

  const handleAutoSubmit = async () => {
    if (!attempt || !quiz) return;
    
    alert('⏰ Time\'s up! Automatically submitting your quiz...');
    
    const answers = quiz.questions.map((q) => ({
      question_id: q.id,
      option_id: selectedAnswers[q.id],
    }));

    try {
      await submitQuizAttempt(attempt.id, answers);
      router.push(`/attempts/${attempt.id}/results`);
    } catch (err) {
      console.error('Auto-submit failed:', err);
      alert('Failed to auto-submit. Please submit manually.');
    }
  };

  useEffect(() => {
    const loadQuiz = async () => {
      try {
        const quizData = await fetchQuiz(quizId);
        console.log('Loaded quiz:', quizData);
        console.log('Questions:', quizData.questions);
        setQuiz(quizData);
      } catch (err) {
        console.error('Error loading quiz:', err);
        setError('Failed to load quiz. Please try again.');
      } finally {
        setIsLoading(false);
      }
    };

    loadQuiz();
  }, [quizId]);

  const handleStartQuiz = async () => {
    try {
      setIsLoading(true);
      
      if (isPreviewMode) {
        // Preview mode: Skip attempt creation, go directly to quiz
        console.log('Preview mode: No attempt will be created');
        setHasStarted(true);
      } else {
        // Regular mode: Create attempt
        const attemptData = await startQuizAttempt(quizId);
        setAttempt(attemptData);
        setHasStarted(true);
      }
    } catch (err: any) {
      const errorMessage = err?.message || 'Failed to start quiz';
      
      // Check if it's an active attempt or max attempts error
      if (errorMessage.includes('active attempt')) {
        setError('active_attempt');
      } else if (errorMessage.includes('maximum number of attempts')) {
        setError(errorMessage);
        setIsMaxAttemptsError(true);
      } else {
        setError(errorMessage);
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleSelectAnswer = (questionId: number, optionId: number) => {
    setSelectedAnswers((prev) => ({
      ...prev,
      [questionId]: optionId,
    }));
  };

  const handleSubmit = async () => {
    if (isPreviewMode) {
      // Preview mode: Just show results and redirect
      alert('Preview completed! Redirecting to creator dashboard...');
      router.push('/creator');
      return;
    }
    
    if (!attempt) return;

    const answers = quiz!.questions.map((q) => ({
      question_id: q.id,
      option_id: selectedAnswers[q.id],
    }));

    try {
      setIsSubmitting(true);
      // Submit the attempt
      const submittedAttempt = await submitQuizAttempt(attempt.id, answers);
      console.log('Attempt submitted:', submittedAttempt);
      
      // Wait a brief moment to ensure database is updated
      await new Promise(resolve => setTimeout(resolve, 500));
      
      // Navigate to results page
      router.push(`/attempts/${attempt.id}/results`);
    } catch (err) {
      console.error('Submit error:', err);
      setError(err instanceof Error ? err.message : 'Failed to submit quiz');
    } finally {
      setIsSubmitting(false);
    }
  };

  // Show loading while checking auth
  if (authLoading || isLoading) {
    return (
      <div className="flex justify-center items-center min-h-screen bg-gray-50 dark:bg-gray-900">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600 dark:text-gray-400">Loading quiz...</p>
        </div>
      </div>
    );
  }

  // Don't render if not authenticated (will redirect)
  if (!isAuthenticated) {
    return null;
  }

  // Show active attempt error with better UI
  if (error === 'active_attempt') {
    return <ActiveAttemptError quizId={quizId} quizTitle={quiz?.title} />;
  }

  if (error) {
    return (
      <div className="max-w-4xl mx-auto p-6 bg-gray-50 dark:bg-gray-900 min-h-screen">
        <div className={`rounded-xl p-6 ${
          isMaxAttemptsError 
            ? 'bg-orange-50 dark:bg-orange-900/20 border-2 border-orange-200 dark:border-orange-800'
            : 'bg-red-50 dark:bg-red-900/20 border-2 border-red-200 dark:border-red-800'
        }`}>
          <div className="flex items-start gap-4">
            <div className="text-4xl">{isMaxAttemptsError ? '⚠️' : '❌'}</div>
            <div className="flex-1">
              <h3 className={`text-lg font-bold mb-2 ${
                isMaxAttemptsError ? 'text-orange-800 dark:text-orange-200' : 'text-red-800 dark:text-red-200'
              }`}>
                {isMaxAttemptsError ? 'Maximum Attempts Reached' : 'Error'}
              </h3>
              
              <p className={`mb-4 ${
                isMaxAttemptsError ? 'text-orange-700 dark:text-orange-300' : 'text-red-700 dark:text-red-300'
              }`}>
                {error}
              </p>
              
              <div className="flex gap-3">
                <button
                  onClick={() => router.push('/')}
                  className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium transition-colors"
                >
                  ← Back to Home
                </button>
                <Link
                  href="/user"
                  className="px-4 py-2 bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-lg hover:bg-gray-300 dark:hover:bg-gray-600 font-medium transition-colors"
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

  if (!quiz) {
    return (
      <div className="max-w-4xl mx-auto p-6">
        <div className="text-center py-12">
          <p className="text-gray-600 dark:text-gray-400">Quiz not found</p>
          <button
            onClick={() => router.push('/')}
            className="mt-4 text-blue-600 hover:text-blue-500"
          >
            Back to Home
          </button>
        </div>
      </div>
    );
  }

  if (!hasStarted) {
    return (
      <div className="max-w-4xl mx-auto p-6 bg-gray-50 dark:bg-gray-900 min-h-screen">
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-8">
          <h1 className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-4">{quiz.title}</h1>
          <p className="text-gray-600 dark:text-gray-400 mb-6">{quiz.description}</p>
          
          <div className="bg-blue-50 dark:bg-blue-900/20 rounded-lg p-6 mb-6">
            <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100 mb-4">Quiz Instructions</h2>
            <ul className="list-disc list-inside space-y-2 text-gray-700 dark:text-gray-300 mb-4">
              <li>This quiz contains <strong className="text-blue-600 dark:text-blue-400">{quiz.questions.length} questions</strong></li>
              <li>Select <strong>one answer</strong> for each question</li>
              <li>Review your answers before submission</li>
              <li>You cannot change answers after submission</li>
            </ul>
          </div>

          <button
            onClick={handleStartQuiz}
            className="w-full bg-blue-600 text-white py-4 px-4 rounded-lg hover:bg-blue-700 font-medium text-lg transition-colors shadow-lg hover:shadow-xl"
          >
            Start Quiz
          </button>
          
          <button
            onClick={() => router.push('/')}
            className="w-full mt-4 text-gray-600 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200 font-medium py-2"
          >
            Cancel
          </button>
        </div>
      </div>
    );
  }

  const answeredCount = Object.keys(selectedAnswers).length;
  const totalQuestions = quiz.questions.length;
  const isComplete = answeredCount === totalQuestions;

  // Format time remaining as MM:SS
  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  // Determine timer color based on remaining time
  const getTimerColor = () => {
    if (timeRemaining === null) return 'text-gray-600 dark:text-gray-400';
    if (timeRemaining <= 60) return 'text-red-600 dark:text-red-400 animate-pulse';
    if (timeRemaining <= 180) return 'text-yellow-600 dark:text-yellow-400';
    return 'text-green-600 dark:text-green-400';
  };

  return (
    <div className="max-w-4xl mx-auto p-4 sm:p-6 bg-gray-50 dark:bg-gray-900 min-h-screen">
      {/* Header */}
      <div className="mb-8 bg-white dark:bg-gray-800 rounded-lg shadow p-6">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold text-gray-900 dark:text-gray-100 mb-2">{quiz.title}</h1>
            {quiz.time_limit && (
              <div className={`flex items-center gap-2 text-lg font-semibold ${getTimerColor()}`}>
                <Clock className="w-6 h-6" />
                <span>Time Remaining: {formatTime(timeRemaining || quiz.time_limit * 60)}</span>
              </div>
            )}
          </div>
          <div className="text-right">
            <span className="text-gray-600 dark:text-gray-400">
              Progress: <strong className="text-blue-600 dark:text-blue-400">{answeredCount}/{totalQuestions}</strong> answered
            </span>
            <div className="text-sm text-gray-500 dark:text-gray-400">
              {Math.round((answeredCount / totalQuestions) * 100)}% Complete
            </div>
          </div>
        </div>
        {/* Progress Bar */}
        <div className="mt-4 bg-gray-200 dark:bg-gray-700 rounded-full h-3">
          <div 
            className="bg-blue-600 h-3 rounded-full transition-all duration-300"
            style={{ width: `${(answeredCount / totalQuestions) * 100}%` }}
          />
        </div>
      </div>

      {/* Questions */}
      <div className="space-y-6 mb-8">
        {quiz.questions.map((question, index) => (
          <div key={question.id} className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6 border-l-4 border-blue-500">
            <h3 className="text-lg sm:text-xl font-semibold text-gray-900 dark:text-gray-100 mb-4">
              <span className="text-blue-600 dark:text-blue-400 mr-2">Question {index + 1}:</span>
              {question.text}
            </h3>
            <div className="space-y-3">
              {question.options.map((option) => (
                <label
                  key={option.id}
                  className={`flex items-center p-4 border-2 rounded-lg cursor-pointer transition-all ${
                    selectedAnswers[question.id] === option.id
                      ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20'
                      : 'border-gray-200 dark:border-gray-700 hover:border-blue-300 dark:hover:border-blue-700'
                  }`}
                >
                  <input
                    type="radio"
                    name={`question-${question.id}`}
                    value={option.id}
                    checked={selectedAnswers[question.id] === option.id}
                    onChange={() => handleSelectAnswer(question.id, option.id)}
                    className="h-5 w-5 text-blue-600 focus:ring-blue-500"
                  />
                  <span className="ml-3 text-gray-700 dark:text-gray-300 font-medium">{option.text}</span>
                </label>
              ))}
            </div>
          </div>
        ))}
      </div>

      {/* Submit Buttons */}
      <div className="flex flex-col sm:flex-row justify-between gap-4 mb-8">
        <button
          onClick={() => router.push('/')}
          className="px-6 py-3 border-2 border-gray-300 dark:border-gray-600 rounded-lg text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-800 font-medium transition-colors"
        >
          Cancel
        </button>
        <button
          onClick={handleSubmit}
          disabled={!isComplete || isSubmitting}
          className="px-8 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed font-medium text-lg transition-all shadow-lg hover:shadow-xl"
        >
          {isSubmitting ? 'Submitting...' : 'Submit Answers'}
        </button>
      </div>
    </div>
  );
}
