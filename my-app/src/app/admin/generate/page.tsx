'use client';

import React, { useState, useEffect } from 'react';
import AdminLayout from '@/components/AdminLayout';
import { useRoleProtection } from '@/hooks/useRoleProtection';
import { generateQuiz, createLesson, searchLessons, generateQuizFromLesson, Lesson, getTokenUsage, getLessons } from '@/lib/api';
import { useRouter } from 'next/navigation';
import { Sparkles, Clock, Hash, CheckCircle, AlertCircle, BookOpen, Upload, Search, FileText, Trash2, Coins, TrendingUp } from 'lucide-react';

function AIGenerateContent() {
  const router = useRouter();
  const [activeTab, setActiveTab] = useState<'topic' | 'lesson'>('topic');

  // Topic-based generation state
  const [topic, setTopic] = useState('');
  const [numQuestions, setNumQuestions] = useState(5);
  const [difficulty, setDifficulty] = useState<'easy' | 'medium' | 'hard'>('medium');
  const [isGenerating, setIsGenerating] = useState(false);
  const [generatedQuiz, setGeneratedQuiz] = useState<any>(null);
  const [error, setError] = useState('');

  // Lesson-based state
  const [showUploadLesson, setShowUploadLesson] = useState(false);
  const [lessonTitle, setLessonTitle] = useState('');
  const [lessonContent, setLessonContent] = useState('');
  const [lessonDescription, setLessonDescription] = useState('');
  const [isUploading, setIsUploading] = useState(false);
  const [uploadedLesson, setUploadedLesson] = useState<Lesson | null>(null);
  const [lessons, setLessons] = useState<Lesson[]>([]);
  const [isLoadingLessons, setIsLoadingLessons] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [isSearching, setIsSearching] = useState(false);
  const [selectedLessonId, setSelectedLessonId] = useState<string>('');

  // Use role protection hook - allow both admin and creator
  const { isLoading, isAuthorized } = useRoleProtection({ requiredRole: ['admin', 'creator'] });

  // Load lessons on mount
  useEffect(() => {
    const loadLessons = async () => {
      setIsLoadingLessons(true);
      try {
        const fetchedLessons = await getLessons();
        setLessons(fetchedLessons);
      } catch (err: any) {
        console.error('Failed to load lessons:', err);
        // Don't show error to user - lessons might just not exist yet
      } finally {
        setIsLoadingLessons(false);
      }
    };

    loadLessons();
  }, []);

  const handleGenerate = async () => {
    if (!topic.trim()) {
      setError('Please enter a topic');
      return;
    }

    setIsGenerating(true);
    setError('');

    try {
      // Call real backend API - it returns the created quiz with questions
      const quizData: any = await generateQuiz(topic, numQuestions, difficulty);
      console.log('Generated quiz:', quizData);

      // The backend returns a QuizInDB object with questions array
      setGeneratedQuiz({
        id: quizData.id,
        title: quizData.title,
        description: quizData.description,
        questions: quizData.questions || [],
        time_limit: quizData.time_limit,
        max_attempts: quizData.max_attempts,
        shuffle_questions: quizData.shuffle_questions
      });
    } catch (err: any) {
      console.error('Generation error:', err);
      setError(err.message || 'Failed to generate quiz. Please check if the backend is running and API key is set.');
    } finally {
      setIsGenerating(false);
    }
  };

  const handleUploadLesson = async () => {
    if (!lessonTitle.trim() || !lessonContent.trim()) {
      setError('Please provide both title and content');
      return;
    }

    setIsUploading(true);
    setError('');

    try {
      const result = await createLesson({
        title: lessonTitle,
        content: lessonContent,
        description: lessonDescription || undefined,
      });

      const newLesson: Lesson = {
        lesson_id: result.lesson_id,
        title: lessonTitle,
        description: lessonDescription,
        chunk_count: result.chunk_count,
      };

      setUploadedLesson(newLesson);
      setLessons([...lessons, newLesson]);
      setSelectedLessonId(newLesson.lesson_id);
      
      // Reset form
      setLessonTitle('');
      setLessonContent('');
      setLessonDescription('');
      setShowUploadLesson(false);
    } catch (err: any) {
      console.error('Upload error:', err);
      setError(err.message || 'Failed to upload lesson');
    } finally {
      setIsUploading(false);
    }
  };

  const handleSearchLessons = async () => {
    if (!searchQuery.trim()) {
      return;
    }

    setIsSearching(true);
    try {
      const results = await searchLessons({
        query: searchQuery,
        limit: 10,
      });
      setSearchResults(results.results);
    } catch (err: any) {
      console.error('Search error:', err);
    } finally {
      setIsSearching(false);
    }
  };

  const handleGenerateFromLesson = async () => {
    if (!selectedLessonId) {
      setError('Please select or upload a lesson first');
      return;
    }

    setIsGenerating(true);
    setError('');

    try {
      const quizData: any = await generateQuizFromLesson(
        selectedLessonId,
        numQuestions,
        difficulty
      );

      setGeneratedQuiz({
        id: quizData.id,
        title: quizData.title,
        description: quizData.description,
        questions: quizData.questions || [],
        time_limit: quizData.time_limit,
        max_attempts: quizData.max_attempts,
        shuffle_questions: quizData.shuffle_questions
      });
    } catch (err: any) {
      console.error('Generation error:', err);
      setError(err.message || 'Failed to generate quiz from lesson');
    } finally {
      setIsGenerating(false);
    }
  };

  const handleSaveQuiz = async () => {
    if (!generatedQuiz) return;

    try {
      // Quiz is already saved to database by the backend!
      // Just show success and redirect
      alert(`Quiz "${generatedQuiz.title}" saved successfully with ${generatedQuiz.questions.length} questions!`);

      // Redirect to quiz management page
      router.push('/admin/quizzes');
    } catch (err: any) {
      console.error('Save error:', err);
      alert('Failed to save quiz');
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600 dark:text-gray-400">Loading...</p>
        </div>
      </div>
    );
  }

  if (!isAuthorized) {
    return null;
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-2">AI Quiz Generator</h1>
        <p className="text-gray-600 dark:text-gray-400">Generate quizzes automatically using AI from topics or uploaded lessons</p>
      </div>

      {/* Tab Selection */}
      <div className="mb-6">
        <div className="flex gap-2 border-b border-gray-200 dark:border-gray-700">
          <button
            onClick={() => setActiveTab('topic')}
            className={`px-6 py-3 font-medium transition-colors ${
              activeTab === 'topic'
                ? 'border-b-2 border-blue-600 text-blue-600 dark:text-blue-400'
                : 'text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-100'
            }`}
          >
            <Sparkles className="w-5 h-5 inline mr-2" />
            From Topic
          </button>
          <button
            onClick={() => setActiveTab('lesson')}
            className={`px-6 py-3 font-medium transition-colors ${
              activeTab === 'lesson'
                ? 'border-b-2 border-blue-600 text-blue-600 dark:text-blue-400'
                : 'text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-100'
            }`}
          >
            <BookOpen className="w-5 h-5 inline mr-2" />
            From Lesson (RAG)
          </button>
        </div>
      </div>

      {activeTab === 'topic' ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Topic-based Generation Form */}
          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
            <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100 mb-6">Generate from Topic</h2>
            <div className="space-y-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Topic *
                </label>
                <input
                  type="text"
                  value={topic}
                  onChange={(e) => setTopic(e.target.value)}
                  placeholder="e.g., Python Programming, World History, Physics"
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Difficulty Level *
                </label>
                <div className="grid grid-cols-3 gap-3">
                  <button
                    type="button"
                    onClick={() => setDifficulty('easy')}
                    className={`py-3 px-4 rounded-lg border-2 font-medium transition-all ${
                      difficulty === 'easy'
                        ? 'border-green-500 bg-green-50 dark:bg-green-900/20 text-green-700 dark:text-green-400'
                        : 'border-gray-300 dark:border-gray-600 text-gray-600 dark:text-gray-400 hover:border-green-400'
                    }`}
                  >
                    😊 Easy
                  </button>
                  <button
                    type="button"
                    onClick={() => setDifficulty('medium')}
                    className={`py-3 px-4 rounded-lg border-2 font-medium transition-all ${
                      difficulty === 'medium'
                        ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20 text-blue-700 dark:text-blue-400'
                        : 'border-gray-300 dark:border-gray-600 text-gray-600 dark:text-gray-400 hover:border-blue-400'
                    }`}
                  >
                    🤔 Medium
                  </button>
                  <button
                    type="button"
                    onClick={() => setDifficulty('hard')}
                    className={`py-3 px-4 rounded-lg border-2 font-medium transition-all ${
                      difficulty === 'hard'
                        ? 'border-red-500 bg-red-50 dark:bg-red-900/20 text-red-700 dark:text-red-400'
                        : 'border-gray-300 dark:border-gray-600 text-gray-600 dark:text-gray-400 hover:border-red-400'
                    }`}
                  >
                    🤯 Hard
                  </button>
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Number of Questions
                </label>
                <div className="flex items-center gap-4">
                  <input
                    type="range"
                    min="3"
                    max="20"
                    value={numQuestions}
                    onChange={(e) => setNumQuestions(parseInt(e.target.value))}
                    className="flex-1"
                  />
                  <span className="text-2xl font-bold text-blue-600 dark:text-blue-400 w-12 text-center">
                    {numQuestions}
                  </span>
                </div>
                <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                  Recommended: 5-10 questions for best results
                </p>
              </div>

              {error && (
                <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-4">
                  <p className="text-sm text-red-800 dark:text-red-200 flex items-start gap-2">
                    <AlertCircle className="w-5 h-5 shrink-0 mt-0.5" />
                    {error}
                  </p>
                </div>
              )}

              <button
                onClick={handleGenerate}
                disabled={isGenerating || !topic.trim()}
                className="w-full py-3 px-4 bg-linear-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 disabled:from-gray-400 disabled:to-gray-500 text-white font-semibold rounded-lg transition-all flex items-center justify-center gap-2 shadow-lg hover:shadow-xl"
              >
                {isGenerating ? (
                  <>
                    <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                    Generating with AI...
                  </>
                ) : (
                  <>
                    <Sparkles className="w-5 h-5" />
                    Generate with AI
                  </>
                )}
              </button>

              <div className="bg-blue-50 dark:bg-blue-900/20 rounded-lg p-4">
                <p className="text-xs text-blue-700 dark:text-blue-300">
                  <strong>💡 Tip:</strong> The AI will generate questions based on your topic and difficulty level.
                  Easy = basic concepts, Medium = intermediate knowledge, Hard = advanced topics.
                </p>
              </div>
            </div>
          </div>

          {/* Preview */}
          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
            <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100 mb-6 flex items-center gap-2">
              <BookOpen className="w-5 h-5" />
              Preview
            </h2>
            {generatedQuiz ? (
              <div className="space-y-4 max-h-150 overflow-y-auto">
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100 mb-2">
                    {generatedQuiz.title}
                  </h3>
                  <p className="text-gray-600 dark:text-gray-400 text-sm mb-4">
                    {generatedQuiz.description}
                  </p>
                  <div className="flex gap-2 mb-4">
                    <span className="px-2 py-1 bg-blue-100 dark:bg-blue-900/20 text-blue-800 dark:text-blue-400 text-xs rounded">
                      {generatedQuiz.questions?.length || 0} questions
                    </span>
                    <span className="px-2 py-1 bg-purple-100 dark:bg-purple-900/20 text-purple-800 dark:text-purple-400 text-xs rounded">
                      {difficulty} difficulty
                    </span>
                  </div>
                </div>

                <div className="space-y-4">
                  {generatedQuiz.questions?.map((q: any, index: number) => (
                    <div key={index} className="bg-gray-50 dark:bg-gray-700 rounded-lg p-4">
                      <p className="font-medium text-gray-900 dark:text-gray-100 mb-3">
                        {index + 1}. {q.text}
                      </p>
                      <div className="space-y-2">
                        {q.options.map((opt: any, optIndex: number) => (
                          <div
                            key={optIndex}
                            className={`flex items-center gap-2 text-sm p-2 rounded ${
                              opt.is_correct
                                ? 'bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800'
                                : 'text-gray-600 dark:text-gray-400'
                            }`}
                          >
                            <span className="w-5 h-5 rounded-full border border-current flex items-center justify-center text-xs">
                              {String.fromCharCode(65 + optIndex)}
                            </span>
                            {opt.text}
                            {opt.is_correct && (
                              <span className="ml-auto text-green-600 dark:text-green-400">
                                <CheckCircle className="w-4 h-4" />
                              </span>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>

                <div className="flex gap-3 pt-4 sticky bottom-0 bg-white dark:bg-gray-800 border-t border-gray-200 dark:border-gray-700">
                  <button
                    onClick={handleSaveQuiz}
                    className="flex-1 py-2 px-4 bg-green-600 hover:bg-green-700 text-white font-semibold rounded-lg transition-colors"
                  >
                    Save Quiz
                  </button>
                  <button
                    onClick={() => setGeneratedQuiz(null)}
                    className="flex-1 py-2 px-4 bg-gray-200 dark:bg-gray-700 hover:bg-gray-300 dark:hover:bg-gray-600 text-gray-800 dark:text-gray-200 font-semibold rounded-lg transition-colors"
                  >
                    Discard
                  </button>
                </div>
              </div>
            ) : (
              <div className="text-center py-12">
                <div className="text-6xl mb-4">🤖</div>
                <p className="text-gray-500 dark:text-gray-400 mb-2">
                  Enter a topic, select difficulty, and click generate
                </p>
                <p className="text-sm text-gray-400 dark:text-gray-500">
                  AI will create questions tailored to your selected level
                </p>
              </div>
            )}
          </div>
        </div>
      ) : (
        /* Lesson-based (RAG) Generation */
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Lesson Upload & Selection */}
          <div className="space-y-6">
            {/* Upload Lesson */}
            <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100 flex items-center gap-2">
                  <Upload className="w-5 h-5" />
                  Upload Lesson
                </h2>
                {!showUploadLesson && (
                  <button
                    onClick={() => setShowUploadLesson(true)}
                    className="text-blue-600 dark:text-blue-400 hover:text-blue-800 dark:hover:text-blue-300 text-sm font-medium"
                  >
                    + New Lesson
                  </button>
                )}
              </div>

              {showUploadLesson ? (
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Lesson Title *
                    </label>
                    <input
                      type="text"
                      value={lessonTitle}
                      onChange={(e) => setLessonTitle(e.target.value)}
                      placeholder="e.g., Introduction to Python"
                      className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Description
                    </label>
                    <input
                      type="text"
                      value={lessonDescription}
                      onChange={(e) => setLessonDescription(e.target.value)}
                      placeholder="Optional description"
                      className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Lesson Content *
                    </label>
                    <textarea
                      value={lessonContent}
                      onChange={(e) => setLessonContent(e.target.value)}
                      rows={8}
                      placeholder="Paste your lesson content here. The AI will use this to generate relevant quiz questions."
                      className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                    <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                      The content will be automatically chunked and indexed for semantic search
                    </p>
                  </div>

                  <div className="flex gap-3">
                    <button
                      onClick={handleUploadLesson}
                      disabled={isUploading || !lessonTitle.trim() || !lessonContent.trim()}
                      className="flex-1 py-2 px-4 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-semibold rounded-lg transition-colors flex items-center justify-center gap-2"
                    >
                      {isUploading ? (
                        <>
                          <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                          Uploading...
                        </>
                      ) : (
                        <>
                          <Upload className="w-4 h-4" />
                          Upload Lesson
                        </>
                      )}
                    </button>
                    <button
                      onClick={() => {
                        setShowUploadLesson(false);
                        setLessonTitle('');
                        setLessonContent('');
                        setLessonDescription('');
                      }}
                      className="px-4 py-2 bg-gray-200 dark:bg-gray-700 hover:bg-gray-300 dark:hover:bg-gray-600 text-gray-800 dark:text-gray-200 font-semibold rounded-lg transition-colors"
                    >
                      Cancel
                    </button>
                  </div>
                </div>
              ) : uploadedLesson ? (
                <div className="bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg p-4">
                  <div className="flex items-start gap-3">
                    <CheckCircle className="w-5 h-5 text-green-600 dark:text-green-400 mt-0.5" />
                    <div>
                      <p className="font-medium text-green-800 dark:text-green-200">{uploadedLesson.title}</p>
                      <p className="text-sm text-green-700 dark:text-green-300">
                        {uploadedLesson.chunk_count} chunks indexed
                      </p>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="text-center py-8 text-gray-500 dark:text-gray-400">
                  <FileText className="w-12 h-12 mx-auto mb-2 opacity-50" />
                  <p>No lessons uploaded yet</p>
                  <p className="text-sm">Upload a lesson to generate quizzes from it</p>
                </div>
              )}
            </div>

            {/* Search Lessons */}
            <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100 mb-4 flex items-center gap-2">
                <Search className="w-5 h-5" />
                Search Lessons
              </h2>
              <div className="flex gap-2 mb-4">
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search for topics in your lessons..."
                  className="flex-1 px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  onKeyPress={(e) => e.key === 'Enter' && handleSearchLessons()}
                />
                <button
                  onClick={handleSearchLessons}
                  disabled={isSearching || !searchQuery.trim()}
                  className="px-4 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-semibold rounded-lg transition-colors"
                >
                  {isSearching ? (
                    <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                  ) : (
                    <Search className="w-5 h-5" />
                  )}
                </button>
              </div>

              {searchResults.length > 0 && (
                <div className="space-y-2 max-h-60 overflow-y-auto">
                  {searchResults.map((result, index) => (
                    <div
                      key={index}
                      className={`p-3 rounded-lg border cursor-pointer transition-colors ${
                        selectedLessonId === result.lesson_id
                          ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20'
                          : 'border-gray-200 dark:border-gray-700 hover:border-blue-300 dark:hover:border-blue-600'
                      }`}
                      onClick={() => setSelectedLessonId(result.lesson_id)}
                    >
                      <div className="flex items-center justify-between">
                        <p className="font-medium text-sm text-gray-900 dark:text-gray-100">
                          {result.lesson_id}
                        </p>
                        <span className="text-xs text-gray-500 dark:text-gray-400">
                          Score: {(result.score * 100).toFixed(0)}%
                        </span>
                      </div>
                      <p className="text-xs text-gray-600 dark:text-gray-400 mt-1 line-clamp-2">
                        {result.text}
                      </p>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Generation Settings */}
            <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100 mb-4">
                Quiz Settings
              </h2>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Selected Lesson
                  </label>
                  <select
                    value={selectedLessonId}
                    onChange={(e) => setSelectedLessonId(e.target.value)}
                    className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  >
                    <option value="">Select a lesson...</option>
                    {lessons.map((lesson) => (
                      <option key={lesson.lesson_id} value={lesson.lesson_id}>
                        {lesson.title} ({lesson.chunk_count} chunks)
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Difficulty Level
                  </label>
                  <div className="grid grid-cols-3 gap-3">
                    <button
                      type="button"
                      onClick={() => setDifficulty('easy')}
                      className={`py-3 px-4 rounded-lg border-2 font-medium transition-all ${
                        difficulty === 'easy'
                          ? 'border-green-500 bg-green-50 dark:bg-green-900/20 text-green-700 dark:text-green-400'
                          : 'border-gray-300 dark:border-gray-600 text-gray-600 dark:text-gray-400 hover:border-green-400'
                      }`}
                    >
                      😊 Easy
                    </button>
                    <button
                      type="button"
                      onClick={() => setDifficulty('medium')}
                      className={`py-3 px-4 rounded-lg border-2 font-medium transition-all ${
                        difficulty === 'medium'
                          ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20 text-blue-700 dark:text-blue-400'
                          : 'border-gray-300 dark:border-gray-600 text-gray-600 dark:text-gray-400 hover:border-blue-400'
                      }`}
                    >
                      🤔 Medium
                    </button>
                    <button
                      type="button"
                      onClick={() => setDifficulty('hard')}
                      className={`py-3 px-4 rounded-lg border-2 font-medium transition-all ${
                        difficulty === 'hard'
                          ? 'border-red-500 bg-red-50 dark:bg-red-900/20 text-red-700 dark:text-red-400'
                          : 'border-gray-300 dark:border-gray-600 text-gray-600 dark:text-gray-400 hover:border-red-400'
                      }`}
                    >
                      🤯 Hard
                    </button>
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Number of Questions
                  </label>
                  <div className="flex items-center gap-4">
                    <input
                      type="range"
                      min="3"
                      max="20"
                      value={numQuestions}
                      onChange={(e) => setNumQuestions(parseInt(e.target.value))}
                      className="flex-1"
                    />
                    <span className="text-2xl font-bold text-blue-600 dark:text-blue-400 w-12 text-center">
                      {numQuestions}
                    </span>
                  </div>
                </div>

                {error && (
                  <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-4">
                    <p className="text-sm text-red-800 dark:text-red-200 flex items-start gap-2">
                      <AlertCircle className="w-5 h-5 shrink-0 mt-0.5" />
                      {error}
                    </p>
                  </div>
                )}

                <button
                  onClick={handleGenerateFromLesson}
                  disabled={isGenerating || !selectedLessonId}
                  className="w-full py-3 px-4 bg-linear-to-r from-green-600 to-blue-600 hover:from-green-700 hover:to-blue-700 disabled:from-gray-400 disabled:to-gray-500 text-white font-semibold rounded-lg transition-all flex items-center justify-center gap-2 shadow-lg hover:shadow-xl"
                >
                  {isGenerating ? (
                    <>
                      <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                      Generating with RAG...
                    </>
                  ) : (
                    <>
                      <Sparkles className="w-5 h-5" />
                      Generate Quiz from Lesson
                    </>
                  )}
                </button>

                <div className="bg-blue-50 dark:bg-blue-900/20 rounded-lg p-4">
                  <p className="text-xs text-blue-700 dark:text-blue-300">
                    <strong>🎯 RAG (Retrieval Augmented Generation):</strong> The AI will search your uploaded
                    lessons for relevant content and generate quiz questions based on the retrieved information.
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Preview */}
          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-100 dark:border-gray-700">
            <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100 mb-6 flex items-center gap-2">
              <BookOpen className="w-5 h-5" />
              Preview
            </h2>
            {generatedQuiz ? (
              <div className="space-y-4 max-h-150 overflow-y-auto">
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100 mb-2">
                    {generatedQuiz.title}
                  </h3>
                  <p className="text-gray-600 dark:text-gray-400 text-sm mb-4">
                    {generatedQuiz.description}
                  </p>
                  <div className="flex gap-2 mb-4">
                    <span className="px-2 py-1 bg-blue-100 dark:bg-blue-900/20 text-blue-800 dark:text-blue-400 text-xs rounded">
                      {generatedQuiz.questions?.length || 0} questions
                    </span>
                    <span className="px-2 py-1 bg-purple-100 dark:bg-purple-900/20 text-purple-800 dark:text-purple-400 text-xs rounded">
                      {difficulty} difficulty
                    </span>
                  </div>
                </div>

                <div className="space-y-4">
                  {generatedQuiz.questions?.map((q: any, index: number) => (
                    <div key={index} className="bg-gray-50 dark:bg-gray-700 rounded-lg p-4">
                      <p className="font-medium text-gray-900 dark:text-gray-100 mb-3">
                        {index + 1}. {q.text}
                      </p>
                      <div className="space-y-2">
                        {q.options.map((opt: any, optIndex: number) => (
                          <div
                            key={optIndex}
                            className={`flex items-center gap-2 text-sm p-2 rounded ${
                              opt.is_correct
                                ? 'bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800'
                                : 'text-gray-600 dark:text-gray-400'
                            }`}
                          >
                            <span className="w-5 h-5 rounded-full border border-current flex items-center justify-center text-xs">
                              {String.fromCharCode(65 + optIndex)}
                            </span>
                            {opt.text}
                            {opt.is_correct && (
                              <span className="ml-auto text-green-600 dark:text-green-400">
                                <CheckCircle className="w-4 h-4" />
                              </span>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>

                <div className="flex gap-3 pt-4 sticky bottom-0 bg-white dark:bg-gray-800 border-t border-gray-200 dark:border-gray-700">
                  <button
                    onClick={handleSaveQuiz}
                    className="flex-1 py-2 px-4 bg-green-600 hover:bg-green-700 text-white font-semibold rounded-lg transition-colors"
                  >
                    Save Quiz
                  </button>
                  <button
                    onClick={() => setGeneratedQuiz(null)}
                    className="flex-1 py-2 px-4 bg-gray-200 dark:bg-gray-700 hover:bg-gray-300 dark:hover:bg-gray-600 text-gray-800 dark:text-gray-200 font-semibold rounded-lg transition-colors"
                  >
                    Discard
                  </button>
                </div>
              </div>
            ) : (
              <div className="text-center py-12">
                <div className="text-6xl mb-4">📚</div>
                <p className="text-gray-500 dark:text-gray-400 mb-2">
                  Upload a lesson and click generate
                </p>
                <p className="text-sm text-gray-400 dark:text-gray-500">
                  AI will create questions based on your lesson content
                </p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default function AIGeneratePage() {
  return (
    <AdminLayout>
      <AIGenerateContent />
    </AdminLayout>
  );
}
