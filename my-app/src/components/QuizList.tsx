'use client';

import React, { useEffect, useState } from 'react';
import { fetchQuizzes } from '@/lib/api';
import { QuizCard } from './QuizCard';

interface Quiz {
  id: number;
  title: string;
  description: string;
  created_at: string;
  is_active?: boolean;
  question_count?: number;
  attempt_count?: number;
}

const QuizList: React.FC = () => {
  const [quizzes, setQuizzes] = useState<Quiz[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const getQuizzes = async () => {
      try {
        const data = await fetchQuizzes();
        console.log('Fetched quizzes:', data);
        setQuizzes(data);
        setError(null);
      } catch (err) {
        console.error('Error fetching quizzes:', err);
        setError(err instanceof Error ? err.message : 'Failed to load quizzes. Please make sure the backend is running.');
      } finally {
        setLoading(false);
      }
    };

    getQuizzes();
  }, []);

  if (loading) {
    return (
      <div className="flex justify-center items-center py-12">
        <div className="text-xl text-gray-600 dark:text-gray-400">Loading quizzes...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-4">
        <p className="text-red-800 dark:text-red-200">{error}</p>
        <p className="text-red-600 dark:text-red-300 text-sm mt-2">
          Make sure the backend API is running at http://localhost:8000
        </p>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {quizzes.length === 0 ? (
        <div className="col-span-full text-center py-12">
          <div className="text-6xl mb-4">📝</div>
          <p className="text-gray-600 dark:text-gray-400 text-lg mb-2">No quizzes available yet.</p>
          <p className="text-gray-500 dark:text-gray-500 mb-4">Be the first to create a quiz!</p>
          <a
            href="/admin/generate"
            className="inline-block px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            Generate Quiz with AI
          </a>
        </div>
      ) : (
        quizzes.map((quiz) => (
          <QuizCard
            key={quiz.id}
            id={quiz.id}
            title={quiz.title}
            description={quiz.description}
            createdAt={quiz.created_at}
            isActive={quiz.is_active ?? true}
          />
        ))
      )}
    </div>
  );
};

export default QuizList;
