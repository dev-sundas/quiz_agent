import React from 'react';
import Link from 'next/link';

interface EmptyStateProps {
  title: string;
  description: string;
  actionLabel?: string;
  actionHref?: string;
  icon?: React.ReactNode;
}

/**
 * Empty State Component
 * Used when there's no data to display
 */
export function EmptyState({
  title,
  description,
  actionLabel,
  actionHref,
  icon,
}: EmptyStateProps) {
  return (
    <div className="text-center py-12 px-4">
      {icon && (
        <div className="mx-auto h-16 w-16 text-gray-300 mb-4">
          {icon}
        </div>
      )}
      
      {!icon && (
        <div className="mx-auto h-16 w-16 text-gray-300 mb-4">
          <svg className="w-full h-full" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1.5}
              d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4"
            />
          </svg>
        </div>
      )}
      
      <h3 className="text-lg font-medium text-gray-900 mb-1">
        {title}
      </h3>
      <p className="text-gray-500 mb-6 max-w-sm mx-auto">
        {description}
      </p>
      
      {actionLabel && actionHref && (
        <Link
          href={actionHref}
          className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-lg text-white bg-blue-600 hover:bg-blue-700 transition-colors shadow-sm"
        >
          {actionLabel}
        </Link>
      )}
    </div>
  );
}

/**
 * No Quizzes Empty State
 */
export function NoQuizzesEmptyState() {
  return (
    <EmptyState
      title="No quizzes available"
      description="There are no quizzes yet. Check back later or create one if you're a creator!"
      actionLabel="Create Quiz"
      actionHref="/quizzes/new"
      icon={
        <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={1.5}
            d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-3 7h3m-3 4h3m-6-4h.01M9 16h.01"
          />
        </svg>
      }
    />
  );
}

/**
 * No Attempts Empty State
 */
export function NoAttemptsEmptyState() {
  return (
    <EmptyState
      title="No attempts yet"
      description="You haven't taken any quizzes yet. Browse our quiz collection and start testing your knowledge!"
      actionLabel="Browse Quizzes"
      actionHref="/"
      icon={
        <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={1.5}
            d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"
          />
        </svg>
      }
    />
  );
}

/**
 * No Results Found Empty State
 */
export function NoResultsEmptyState({ searchQuery }: { searchQuery?: string }) {
  return (
    <EmptyState
      title={searchQuery ? `No results for "${searchQuery}"` : "No results found"}
      description={
        searchQuery
          ? "Try adjusting your search terms or browse all quizzes."
          : "Try adjusting your filters or search terms."
      }
      actionLabel="Browse All Quizzes"
      actionHref="/"
    />
  );
}

/**
 * Quiz Completed Empty State
 */
export function QuizCompletedEmptyState({ quizId }: { quizId: number }) {
  return (
    <EmptyState
      title="You've completed this quiz!"
      description="Great job! You can view your results or try another quiz."
      actionLabel="View Results"
      actionHref={`/attempts`}
      icon={
        <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={1.5}
            d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
          />
        </svg>
      }
    />
  );
}
