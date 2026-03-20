import React from 'react';

interface ProgressIndicatorProps {
  current: number;
  total: number;
  showPercentage?: boolean;
}

/**
 * Progress Indicator Component
 * Shows quiz progress with a progress bar and question counter
 */
export function ProgressIndicator({
  current,
  total,
  showPercentage = true,
}: ProgressIndicatorProps) {
  const percentage = Math.round((current / total) * 100);

  return (
    <div className="w-full">
      {/* Header with counter */}
      <div className="flex justify-between items-center mb-2">
        <span className="text-sm font-medium text-gray-700">
          Question {current} of {total}
        </span>
        {showPercentage && (
          <span className="text-sm font-medium text-blue-600">
            {percentage}% complete
          </span>
        )}
      </div>

      {/* Progress bar */}
      <div className="w-full bg-gray-200 rounded-full h-2 overflow-hidden">
        <div
          className="progress-bar bg-gradient-to-r from-blue-500 to-blue-600 h-2 rounded-full transition-all duration-300 ease-in-out"
          style={{ width: `${percentage}%` }}
        />
      </div>

      {/* Milestone markers */}
      <div className="flex justify-between mt-2 text-xs text-gray-500">
        <span>Start</span>
        <span>25%</span>
        <span>50%</span>
        <span>75%</span>
        <span>Complete</span>
      </div>
    </div>
  );
}

/**
 * Compact Progress Indicator for mobile
 */
export function CompactProgress({ current, total }: { current: number; total: number }) {
  const percentage = Math.round((current / total) * 100);

  return (
    <div className="w-full">
      <div className="flex justify-between text-xs text-gray-600 mb-1">
        <span>Q{current}/{total}</span>
        <span>{percentage}%</span>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-1.5">
        <div
          className="bg-blue-600 h-1.5 rounded-full transition-all duration-300"
          style={{ width: `${percentage}%` }}
        />
      </div>
    </div>
  );
}

/**
 * Question Navigator Dots
 */
export function QuestionNavigator({
  total,
  current,
  answered,
  flagged,
  onNavigate,
}: {
  total: number;
  current: number;
  answered: number[];
  flagged: number[];
  onNavigate: (questionNumber: number) => void;
}) {
  return (
    <div className="flex flex-wrap gap-2 p-4 bg-gray-50 rounded-lg">
      {Array.from({ length: total }, (_, i) => i + 1).map((num) => {
        const isAnswered = answered.includes(num);
        const isFlagged = flagged.includes(num);
        const isCurrent = num === current;

        return (
          <button
            key={num}
            onClick={() => onNavigate(num)}
            className={`
              w-8 h-8 rounded-lg text-sm font-medium transition-all duration-200
              ${
                isCurrent
                  ? 'bg-blue-600 text-white ring-2 ring-blue-300 ring-offset-2'
                  : isFlagged
                  ? 'bg-yellow-100 text-yellow-800 border-2 border-yellow-400'
                  : isAnswered
                  ? 'bg-green-100 text-green-700'
                  : 'bg-white text-gray-700 border border-gray-300 hover:border-blue-400'
              }
            `}
          >
            {num}
            {isFlagged && (
              <span className="absolute -top-1 -right-1">🚩</span>
            )}
          </button>
        );
      })}
    </div>
  );
}
