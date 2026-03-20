'use client';

import React from 'react';
import Navbar from '@/components/Navbar';
import Footer from '@/components/Footer';
import QuizList from '@/components/QuizList';
import { AuthProvider } from '@/contexts/AuthContext';

export default function QuizzesPage() {
  return (
    <AuthProvider>
      <Navbar />
      <main className="min-h-screen bg-gray-50 dark:bg-gray-950">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="mb-8">
            <h1 className="text-4xl font-bold text-gray-900 dark:text-gray-100 mb-2">
              All Quizzes
            </h1>
            <p className="text-gray-600 dark:text-gray-400">
              Browse and take quizzes to test your knowledge
            </p>
          </div>
          <QuizList />
        </div>
      </main>
      <Footer />
    </AuthProvider>
  );
}
