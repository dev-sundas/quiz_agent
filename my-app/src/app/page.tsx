'use client';

import QuizList from '@/components/QuizList';
import Navbar from '@/components/Navbar';
import Hero from '@/components/Hero';
import CTA from '@/components/CTA';
import Footer from '@/components/Footer';
import { AuthProvider, useAuth } from '@/contexts/AuthContext';

function HomePageContent() {
  const { isAuthenticated, user } = useAuth();

  return (
    <>
      <Hero isAuthenticated={isAuthenticated} />
      <section className="py-20 bg-white dark:bg-gray-950">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 dark:text-gray-100 mb-4">
              Available Quizzes
            </h2>
            <p className="text-lg text-gray-600 dark:text-gray-400">
              {isAuthenticated 
                ? `Start learning, ${user?.username}! Choose a quiz to begin.`
                : 'Browse our collection of quizzes and start learning today'}
            </p>
          </div>
          <QuizList />
        </div>
      </section>
      <CTA />
      <Footer />
    </>
  );
}

export default function Home() {
  return (
    <AuthProvider>
      <Navbar />
      <main className="min-h-screen">
        <HomePageContent />
      </main>
    </AuthProvider>
  );
}
