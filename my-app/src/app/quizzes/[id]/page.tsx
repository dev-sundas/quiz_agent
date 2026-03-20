'use client';

import React from 'react';
import { useParams } from 'next/navigation';
import QuizTaking from '@/components/QuizTaking';
import { AuthProvider } from '@/contexts/AuthContext';

function QuizPageContent() {
  const params = useParams();
  const quizId = parseInt(params.id as string, 10);

  return <QuizTaking quizId={quizId} />;
}

export default function QuizPage() {
  return (
    <AuthProvider>
      <QuizPageContent />
    </AuthProvider>
  );
}
