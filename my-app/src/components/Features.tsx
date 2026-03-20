'use client';

import React from 'react';
import { Brain, BarChart3, Zap, Trophy, Smartphone, Target } from 'lucide-react';

const features = [
  {
    icon: Brain,
    title: 'AI-Generated Quizzes',
    description: 'Create custom quizzes instantly using AI. Just enter a topic and let our system generate quality questions.',
  },
  {
    icon: BarChart3,
    title: 'Detailed Analytics',
    description: 'Track your progress with comprehensive analytics. See your strengths and areas for improvement.',
  },
  {
    icon: Zap,
    title: 'Instant Feedback',
    description: 'Get immediate results after each quiz. Learn from mistakes with detailed explanations.',
  },
  {
    icon: Trophy,
    title: 'Compete & Grow',
    description: 'Challenge yourself and others. Climb the leaderboard and earn achievements.',
  },
  {
    icon: Smartphone,
    title: 'Learn Anywhere',
    description: 'Access quizzes on any device. Study at your own pace, anytime, anywhere.',
  },
  {
    icon: Target,
    title: 'Personalized Learning',
    description: 'Get quiz recommendations based on your performance and interests.',
  },
];

export default function Features() {
  return (
    <section className="py-20 bg-gray-50 dark:bg-gray-900">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="text-center mb-16">
          <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 dark:text-gray-100 mb-4">
            Why Choose Quiz Agent?
          </h2>
          <p className="text-lg text-gray-600 dark:text-gray-400 max-w-2xl mx-auto">
            Everything you need to create, take, and manage interactive quizzes in one platform.
          </p>
        </div>

        {/* Features Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {features.map((feature, index) => (
            <div
              key={index}
              className="bg-white dark:bg-gray-800 rounded-2xl p-8 shadow-sm hover:shadow-lg transition-all duration-300 border border-gray-100 dark:border-gray-700 hover:-translate-y-1"
            >
              {/* Icon */}
              <div className="w-12 h-12 bg-blue-100 dark:bg-blue-900/20 rounded-lg flex items-center justify-center mb-4">
                <feature.icon className="w-6 h-6 text-blue-600 dark:text-blue-400" />
              </div>
              
              {/* Title */}
              <h3 className="text-xl font-semibold text-gray-900 dark:text-gray-100 mb-3">
                {feature.title}
              </h3>
              
              {/* Description */}
              <p className="text-gray-600 dark:text-gray-400 leading-relaxed">
                {feature.description}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
