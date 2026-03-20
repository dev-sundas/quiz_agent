'use client';

import React, { useState, useEffect, useCallback } from 'react';

interface TimerProps {
  startTime?: number; // Timestamp in seconds
  limitSeconds?: number; // Optional time limit
  onTimeUp?: () => void;
  showElapsed?: boolean;
}

/**
 * Quiz Timer Component
 * Shows elapsed time and/or countdown
 */
export function Timer({
  startTime,
  limitSeconds,
  onTimeUp,
  showElapsed = true,
}: TimerProps) {
  const [elapsed, setElapsed] = useState(0);
  const [remaining, setRemaining] = useState<number | null>(
    limitSeconds || null
  );
  const [isWarning, setIsWarning] = useState(false);

  // Format time as HH:MM:SS or MM:SS
  const formatTime = useCallback((seconds: number) => {
    const hrs = Math.floor(seconds / 3600);
    const mins = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;

    if (hrs > 0) {
      return `${hrs.toString().padStart(2, '0')}:${mins
        .toString()
        .padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    return `${mins.toString().padStart(2, '0')}:${secs
      .toString()
      .padStart(2, '0')}`;
  }, []);

  useEffect(() => {
    const interval = setInterval(() => {
      const now = Date.now() / 1000;
      const newElapsed = startTime ? Math.floor(now - startTime) : 0;
      setElapsed(newElapsed);

      if (limitSeconds) {
        const newRemaining = Math.max(0, limitSeconds - newElapsed);
        setRemaining(newRemaining);

        // Warning when less than 1 minute remaining
        setIsWarning(newRemaining < 60);

        if (newRemaining === 0 && onTimeUp) {
          onTimeUp();
        }
      }
    }, 1000);

    return () => clearInterval(interval);
  }, [startTime, limitSeconds, onTimeUp]);

  return (
    <div className="flex items-center space-x-2">
      {/* Timer Icon */}
      <svg
        className={`w-5 h-5 ${
          isWarning ? 'text-red-500 animate-pulse' : 'text-gray-500'
        }`}
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth={2}
          d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"
        />
      </svg>

      {/* Elapsed Time */}
      {showElapsed && (
        <span className="text-sm font-mono text-gray-700">
          +{formatTime(elapsed)}
        </span>
      )}

      {/* Remaining Time (if limit set) */}
      {limitSeconds && remaining !== null && (
        <span
          className={`text-sm font-mono font-medium ${
            isWarning ? 'text-red-600' : 'text-gray-700'
          }`}
        >
          {formatTime(remaining)}
        </span>
      )}
    </div>
  );
}

/**
 * Countdown Timer for quiz start
 */
export function CountdownTimer({ seconds, onComplete }: { seconds: number; onComplete?: () => void }) {
  const [remaining, setRemaining] = useState(seconds);

  useEffect(() => {
    if (remaining <= 0) {
      onComplete?.();
      return;
    }

    const interval = setInterval(() => {
      setRemaining((prev) => prev - 1);
    }, 1000);

    return () => clearInterval(interval);
  }, [remaining, onComplete]);

  return (
    <div className="text-center">
      <div className="text-6xl font-bold text-blue-600 mb-2 animate-pulse">
        {remaining}
      </div>
      <p className="text-gray-600">Get ready...</p>
    </div>
  );
}

/**
 * Time's Up Modal
 */
export function TimeUpModal({ onSubmit }: { onSubmit: () => void }) {
  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 animate-fade-in">
      <div className="bg-white rounded-xl p-8 max-w-md mx-4 text-center animate-scale-in shadow-2xl">
        <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <svg
            className="w-8 h-8 text-red-600"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
            />
          </svg>
        </div>
        <h2 className="text-2xl font-bold text-gray-900 mb-2">
          Time&apos;s Up!
        </h2>
        <p className="text-gray-600 mb-6">
          Your time has expired. Submit your answers now.
        </p>
        <button
          onClick={onSubmit}
          className="w-full bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 transition-colors font-medium"
        >
          Submit Answers
        </button>
      </div>
    </div>
  );
}
