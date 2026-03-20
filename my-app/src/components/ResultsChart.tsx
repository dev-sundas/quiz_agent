import React from 'react';

interface ScoreChartProps {
  score: number;
  total: number;
  percentage?: number;
  size?: 'sm' | 'md' | 'lg';
  showLabel?: boolean;
}

/**
 * Circular Score Chart Component
 * Displays score as a circular progress indicator
 */
export function ScoreChart({
  score,
  total,
  percentage,
  size = 'md',
  showLabel = true,
}: ScoreChartProps) {
  const calculatedPercentage = percentage || (score / total) * 100;
  
  const sizeConfig = {
    sm: { width: 80, strokeWidth: 8, fontSize: 'text-lg' },
    md: { width: 120, strokeWidth: 10, fontSize: 'text-2xl' },
    lg: { width: 200, strokeWidth: 12, fontSize: 'text-4xl' },
  };

  const { width, strokeWidth, fontSize } = sizeConfig[size];
  const radius = (width - strokeWidth) / 2;
  const circumference = radius * 2 * Math.PI;
  const offset = circumference - (calculatedPercentage / 100) * circumference;

  // Determine color based on percentage
  const getColor = (pct: number) => {
    if (pct >= 90) return 'text-green-500';
    if (pct >= 70) return 'text-blue-500';
    if (pct >= 50) return 'text-yellow-500';
    return 'text-red-500';
  };

  const colorClass = getColor(calculatedPercentage);

  return (
    <div className="inline-flex flex-col items-center">
      <div className="relative" style={{ width, height: width }}>
        {/* Background circle */}
        <svg
          className="transform -rotate-90"
          width={width}
          height={width}
        >
          <circle
            className="text-gray-200"
            strokeWidth={strokeWidth}
            stroke="currentColor"
            fill="transparent"
            r={radius}
            cx={width / 2}
            cy={width / 2}
          />
          {/* Progress circle */}
          <circle
            className={`${colorClass} transition-all duration-1000 ease-out`}
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            strokeLinecap="round"
            stroke="currentColor"
            fill="transparent"
            r={radius}
            cx={width / 2}
            cy={width / 2}
          />
        </svg>
        
        {/* Center label */}
        {showLabel && (
          <div className="absolute inset-0 flex items-center justify-center">
            <span className={`${fontSize} font-bold ${colorClass}`}>
              {Math.round(calculatedPercentage)}%
            </span>
          </div>
        )}
      </div>
      
      {/* Score text */}
      <div className="mt-2 text-center">
        <p className="text-sm text-gray-600">
          <span className="font-semibold text-gray-900">{score}</span> out of{' '}
          <span className="font-semibold text-gray-900">{total}</span>
        </p>
      </div>
    </div>
  );
}

/**
 * Score Distribution Bar Chart
 */
export function ScoreDistributionChart({
  distribution,
}: {
  distribution: { bucket: number; count: number }[];
}) {
  const maxCount = Math.max(...distribution.map((d) => d.count), 1);

  return (
    <div className="w-full">
      <h4 className="text-sm font-medium text-gray-700 mb-3">
        Score Distribution
      </h4>
      <div className="flex items-end space-x-1 h-32">
        {distribution.map((item, index) => {
          const height = (item.count / maxCount) * 100;
          return (
            <div
              key={index}
              className="flex-1 flex flex-col items-center group"
            >
              <div className="relative w-full">
                <div
                  className="bg-blue-500 rounded-t transition-all duration-300 group-hover:bg-blue-600"
                  style={{ height: `${Math.max(height, 4)}%` }}
                />
                {item.count > 0 && (
                  <div className="absolute -top-6 left-1/2 transform -translate-x-1/2 text-xs text-gray-600 opacity-0 group-hover:opacity-100 transition-opacity">
                    {item.count}
                  </div>
                )}
              </div>
              <div className="text-xs text-gray-500 mt-1">{item.bucket}</div>
            </div>
          );
        })}
      </div>
      <div className="flex justify-between text-xs text-gray-500 mt-2">
        <span>0</span>
        <span>Score</span>
        <span>100</span>
      </div>
    </div>
  );
}

/**
 * Answer Breakdown Component
 */
export function AnswerBreakdown({
  correct,
  incorrect,
  total,
}: {
  correct: number;
  incorrect: number;
  total: number;
}) {
  const correctPercentage = (correct / total) * 100;
  const incorrectPercentage = (incorrect / total) * 100;

  return (
    <div className="w-full">
      <div className="flex justify-between text-sm mb-2">
        <span className="text-green-600 font-medium">
          ✓ {correct} Correct
        </span>
        <span className="text-red-600 font-medium">
          ✕ {incorrect} Incorrect
        </span>
      </div>
      <div className="flex h-3 rounded-full overflow-hidden bg-gray-100">
        <div
          className="bg-green-500 transition-all duration-500"
          style={{ width: `${correctPercentage}%` }}
        />
        <div
          className="bg-red-500 transition-all duration-500"
          style={{ width: `${incorrectPercentage}%` }}
        />
      </div>
    </div>
  );
}

/**
 * Results Summary Component
 */
export function ResultsSummary({
  score,
  total,
  timeTaken,
  accuracy,
}: {
  score: number;
  total: number;
  timeTaken: string;
  accuracy: number;
}) {
  const percentage = (score / total) * 100;

  const getMessage = (pct: number) => {
    if (pct >= 90) return { emoji: '🎉', text: 'Excellent!' };
    if (pct >= 70) return { emoji: '👍', text: 'Good job!' };
    if (pct >= 50) return { emoji: '📚', text: 'Keep practicing!' };
    return { emoji: '💪', text: 'Keep studying!' };
  };

  const { emoji, text } = getMessage(percentage);

  return (
    <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
      <div className="text-center mb-6">
        <div className="text-4xl mb-2">{emoji}</div>
        <h3 className="text-xl font-bold text-gray-900">{text}</h3>
        <p className="text-gray-600">You scored {score} out of {total}</p>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div className="text-center p-4 bg-gray-50 rounded-lg">
          <div className="text-2xl font-bold text-blue-600">
            {Math.round(percentage)}%
          </div>
          <div className="text-xs text-gray-600 mt-1">Accuracy</div>
        </div>
        <div className="text-center p-4 bg-gray-50 rounded-lg">
          <div className="text-2xl font-bold text-green-600">{timeTaken}</div>
          <div className="text-xs text-gray-600 mt-1">Time Taken</div>
        </div>
      </div>
    </div>
  );
}
