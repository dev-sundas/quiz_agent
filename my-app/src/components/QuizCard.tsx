import Link from 'next/link';
import { BookOpen, Users, TrendingUp, ChevronRight, Clock, AlertCircle, CheckCircle } from 'lucide-react';

interface QuizCardProps {
  id: number;
  title: string;
  description: string;
  questionCount?: number;
  attemptCount?: number;
  avgScore?: number;
  createdAt?: string;
  creatorName?: string;
  timeLimit?: number | null;
  maxAttempts?: number | null;
  isActive?: boolean;
}

/**
 * Modern Quiz Card Component with hover animations
 */
export function QuizCard({
  id,
  title,
  description,
  questionCount = 0,
  attemptCount = 0,
  avgScore = 0,
  creatorName,
  timeLimit,
  maxAttempts,
  isActive = true,
}: QuizCardProps) {
  // Truncate description if too long
  const truncatedDescription =
    description && description.length > 100
      ? `${description.substring(0, 100)}...`
      : description;

  // Quiz is disabled only if inactive
  const isDisabled = !isActive;

  return (
    <Link href={isDisabled ? '#' : `/quizzes/${id}`}>
      <div className={`rounded-xl shadow-sm border p-6 card-hover h-full flex flex-col transition-all duration-300 ${
        isDisabled
          ? 'bg-gray-100 dark:bg-gray-800/50 border-gray-200 dark:border-gray-700 cursor-not-allowed'
          : 'bg-white dark:bg-gray-800 border-gray-100 dark:border-gray-700'
      }`}>
        {/* Status Badges */}
        <div className="flex items-center justify-between mb-3">
          <div className={`px-2 py-1 rounded text-xs font-semibold flex items-center gap-1 ${
            isActive
              ? 'bg-green-100 text-green-800 dark:bg-green-900/20 dark:text-green-400'
              : 'bg-red-100 text-red-800 dark:bg-red-900/20 dark:text-red-400'
          }`}>
            {isActive ? <CheckCircle className="w-3 h-3" /> : <AlertCircle className="w-3 h-3" />}
            {isActive ? 'Active' : 'Inactive'}
          </div>
          {timeLimit && (
            <div className="flex items-center gap-1 text-xs text-gray-500 dark:text-gray-400">
              <Clock className="w-3 h-3" />
              {timeLimit} min
            </div>
          )}
        </div>

        {/* Header */}
        <div className="flex items-start justify-between mb-3">
          <div className="flex-1">
            <h3 className={`text-lg font-semibold line-clamp-2 transition-colors ${
              isDisabled ? 'text-gray-600 dark:text-gray-400' : 'hover:text-blue-600 dark:hover:text-blue-400'
            }`}>
              {title}
            </h3>
          </div>
          <div className="ml-2 shrink-0">
            <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${
              isDisabled
                ? 'bg-gray-200 dark:bg-gray-700'
                : isActive
                  ? 'bg-blue-50 dark:bg-blue-900/20'
                  : 'bg-gray-200 dark:bg-gray-700'
            }`}>
              <BookOpen className={`w-5 h-5 ${
                isDisabled ? 'text-gray-500 dark:text-gray-400' : isActive ? 'text-blue-600 dark:text-blue-400' : 'text-gray-500 dark:text-gray-400'
              }`} />
            </div>
          </div>
        </div>

        {/* Description */}
        <p className={`text-sm mb-4 line-clamp-2 flex-1 ${
          isDisabled ? 'text-gray-500 dark:text-gray-500' : isActive ? 'text-gray-600 dark:text-gray-400' : 'text-gray-500 dark:text-gray-500'
        }`}>
          {truncatedDescription || 'No description provided'}
        </p>

        {/* Stats */}
        <div className="flex items-center space-x-4 text-xs text-gray-500 dark:text-gray-400 mb-4">
          {questionCount > 0 && (
            <div className="flex items-center">
              <BookOpen className="w-4 h-4 mr-1" />
              {questionCount} {questionCount === 1 ? 'question' : 'questions'}
            </div>
          )}
          {attemptCount > 0 && (
            <div className="flex items-center">
              <Users className="w-4 h-4 mr-1" />
              {attemptCount} {attemptCount === 1 ? 'attempt' : 'attempts'}
            </div>
          )}
          {avgScore > 0 && (
            <div className="flex items-center">
              <TrendingUp className="w-4 h-4 mr-1" />
              {avgScore}% avg
            </div>
          )}
          {maxAttempts && (
            <div className="flex items-center">
              <AlertCircle className="w-4 h-4 mr-1" />
              Max {maxAttempts} {maxAttempts === 1 ? 'attempt' : 'attempts'}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className={`pt-4 border-t flex items-center justify-between ${
          isDisabled ? 'border-gray-200 dark:border-gray-600' : isActive ? 'border-gray-100 dark:border-gray-700' : 'border-gray-200 dark:border-gray-600'
        }`}>
          {creatorName && (
            <span className="text-xs text-gray-500 dark:text-gray-400">
              by {creatorName}
            </span>
          )}
          <span className={`text-sm font-medium transition-colors flex items-center ${
            isDisabled
              ? 'text-gray-400 dark:text-gray-500'
              : isActive
                ? 'text-blue-600 dark:text-blue-400 group-hover:text-blue-700 dark:group-hover:text-blue-300'
                : 'text-gray-400 dark:text-gray-500'
          }`}>
            {isActive ? (
              <>
                Take Quiz <ChevronRight className="w-4 h-4 ml-1" />
              </>
            ) : (
              <>
                Disabled <ChevronRight className="w-4 h-4 ml-1" />
              </>
            )}
          </span>
        </div>
      </div>
    </Link>
  );
}

/**
 * Quiz Grid Component
 */
export function QuizGrid({ quizzes }: { quizzes: QuizCardProps[] }) {
  if (quizzes.length === 0) {
    return null;
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 animate-fade-in">
      {quizzes.map((quiz) => (
        <QuizCard key={quiz.id} {...quiz} />
      ))}
    </div>
  );
}
