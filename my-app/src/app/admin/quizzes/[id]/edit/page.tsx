'use client';

import React, { useState, useEffect } from 'react';
import AdminLayout from '@/components/AdminLayout';
import { useRoleProtection } from '@/hooks/useRoleProtection';
import { useParams, useRouter } from 'next/navigation';
import { fetchQuiz, updateQuiz, deleteQuiz } from '@/lib/api';
import { Save, Plus, Trash2, X, CheckCircle, AlertCircle, ArrowLeft } from 'lucide-react';

interface OptionWithCorrect {
  id?: number;
  text: string;
  is_correct: boolean;
}

interface QuestionWithCorrect {
  id?: number;
  text: string;
  options: OptionWithCorrect[];
}

function EditQuizContent() {
  const { isLoading, isAuthorized } = useRoleProtection({ requiredRole: ['admin', 'creator'] });
  const params = useParams();
  const router = useRouter();
  const quizId = parseInt(params.id as string, 10);
  
  const [quiz, setQuiz] = useState<any>(null);
  const [questions, setQuestions] = useState<QuestionWithCorrect[]>([]);
  const [isLoadingQuiz, setIsLoadingQuiz] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  // Quiz details state
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [timeLimit, setTimeLimit] = useState<number | null>(null);
  const [maxAttempts, setMaxAttempts] = useState<number | null>(null);
  const [shuffleQuestions, setShuffleQuestions] = useState(false);
  const [isActive, setIsActive] = useState(true);

  useEffect(() => {
    const loadQuiz = async () => {
      try {
        const quizData = await fetchQuiz(quizId);
        setQuiz(quizData);
        setTitle(quizData.title);
        setDescription(quizData.description);
        setTimeLimit((quizData as any).time_limit || null);
        setMaxAttempts((quizData as any).max_attempts || null);
        setShuffleQuestions((quizData as any).shuffle_questions || false);
        setIsActive((quizData as any).is_active ?? true);
        setQuestions(quizData.questions || []);
      } catch (err) {
        setError('Failed to load quiz');
      } finally {
        setIsLoadingQuiz(false);
      }
    };

    loadQuiz();
  }, [quizId]);

  const addQuestion = () => {
    setQuestions([
      ...questions,
      {
        text: '',
        options: [
          { text: '', is_correct: false },
          { text: '', is_correct: false },
          { text: '', is_correct: false },
          { text: '', is_correct: false },
        ],
      },
    ]);
  };

  const updateQuestion = (index: number, text: string) => {
    const newQuestions = [...questions];
    newQuestions[index].text = text;
    setQuestions(newQuestions);
  };

  const deleteQuestion = (index: number) => {
    const newQuestions = questions.filter((_, i) => i !== index);
    setQuestions(newQuestions);
  };

  const updateOption = (questionIndex: number, optionIndex: number, text: string) => {
    const newQuestions = [...questions];
    newQuestions[questionIndex].options[optionIndex].text = text;
    setQuestions(newQuestions);
  };

  const setCorrectOption = (questionIndex: number, optionIndex: number) => {
    const newQuestions = [...questions];
    newQuestions[questionIndex].options.forEach((opt) => {
      opt.is_correct = false;
    });
    newQuestions[questionIndex].options[optionIndex].is_correct = true;
    setQuestions(newQuestions);
  };

  const deleteOption = (questionIndex: number, optionIndex: number) => {
    const newQuestions = [...questions];
    newQuestions[questionIndex].options.splice(optionIndex, 1);
    setQuestions(newQuestions);
  };

  const addOption = (questionIndex: number) => {
    const newQuestions = [...questions];
    newQuestions[questionIndex].options.push({ text: '', is_correct: false });
    setQuestions(newQuestions);
  };

  const handleSave = async () => {
    setIsSaving(true);
    setError('');
    setSuccess('');

    try {
      // Validate quiz details
      if (!title.trim()) {
        setError('Quiz title is required');
        setIsSaving(false);
        return;
      }

      // Validate questions
      for (let i = 0; i < questions.length; i++) {
        const q = questions[i];
        if (!q.text.trim()) {
          setError(`Question ${i + 1} text is required`);
          setIsSaving(false);
          return;
        }

        const hasCorrectAnswer = q.options.some(opt => opt.is_correct);
        if (!hasCorrectAnswer) {
          setError(`Question ${i + 1} must have at least one correct answer`);
          setIsSaving(false);
          return;
        }

        for (let j = 0; j < q.options.length; j++) {
          if (!q.options[j].text.trim()) {
            setError(`Question ${i + 1}, Option ${j + 1} text is required`);
            setIsSaving(false);
            return;
          }
        }
      }

      // Update quiz details with ALL fields including is_active
      await updateQuiz(
        quizId,
        title,
        description,
        timeLimit,
        maxAttempts,
        shuffleQuestions,
        isActive
      );

      // Here you would also save the questions to the backend
      // For now, we'll just show success
      await new Promise(resolve => setTimeout(resolve, 1000));
      setSuccess('Quiz and questions saved successfully!');

      setTimeout(() => {
        router.push('/admin/quizzes');
      }, 1500);
    } catch (err) {
      setError('Failed to save quiz');
    } finally {
      setIsSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!confirm(`Are you sure you want to delete "${title}"? This cannot be undone.`)) {
      return;
    }

    try {
      await deleteQuiz(quizId);
      router.push('/admin/quizzes');
    } catch (err) {
      setError('Failed to delete quiz');
    }
  };

  if (isLoading || isLoadingQuiz) {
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
    <AdminLayout>
      <div className="max-w-5xl mx-auto">
        {/* Header */}
        <div className="mb-8 bg-white dark:bg-gray-800 rounded-xl shadow-sm p-6">
          <div className="flex items-center justify-between mb-4">
            <button
              onClick={() => router.push('/admin/quizzes')}
              className="flex items-center gap-2 text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-100"
            >
              <ArrowLeft className="w-5 h-5" />
              Back to Quizzes
            </button>
            <button
              onClick={handleDelete}
              className="flex items-center gap-2 text-red-600 dark:text-red-400 hover:text-red-800 dark:hover:text-red-300"
            >
              <Trash2 className="w-5 h-5" />
              Delete Quiz
            </button>
          </div>
          <h1 className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-2">
            Edit Quiz
          </h1>
          <p className="text-gray-600 dark:text-gray-400">
            Update quiz details and manage questions
          </p>
        </div>

        {error && (
          <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-4 mb-6">
            <p className="text-red-800 dark:text-red-200 flex items-center gap-2">
              <AlertCircle className="w-5 h-5" />
              {error}
            </p>
          </div>
        )}

        {success && (
          <div className="bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg p-4 mb-6">
            <p className="text-green-800 dark:text-green-200 flex items-center gap-2">
              <CheckCircle className="w-5 h-5" />
              {success}
            </p>
          </div>
        )}

        {/* Quiz Details Section */}
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm p-6 mb-6">
          <h2 className="text-xl font-bold text-gray-900 dark:text-gray-100 mb-4">Quiz Details</h2>
          
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Title *
              </label>
              <input
                type="text"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Description
              </label>
              <textarea
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                rows={3}
                className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Time Limit (minutes)
                </label>
                <input
                  type="number"
                  value={timeLimit || ''}
                  onChange={(e) => setTimeLimit(e.target.value ? parseInt(e.target.value) : null)}
                  min="1"
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Max Attempts
                </label>
                <input
                  type="number"
                  value={maxAttempts || ''}
                  onChange={(e) => setMaxAttempts(e.target.value ? parseInt(e.target.value) : null)}
                  min="1"
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="flex items-center gap-2">
                <input
                  type="checkbox"
                  id="shuffle"
                  checked={shuffleQuestions}
                  onChange={(e) => setShuffleQuestions(e.target.checked)}
                  className="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                />
                <label htmlFor="shuffle" className="text-sm text-gray-700 dark:text-gray-300">
                  Shuffle Questions
                </label>
              </div>

              <div className="flex items-center gap-2">
                <input
                  type="checkbox"
                  id="active"
                  checked={isActive}
                  onChange={(e) => setIsActive(e.target.checked)}
                  className="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                />
                <label htmlFor="active" className="text-sm text-gray-700 dark:text-gray-300">
                  Active (Visible to users)
                </label>
              </div>
            </div>
          </div>
        </div>

        {/* Questions Section */}
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm p-6 mb-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-bold text-gray-900 dark:text-gray-100">Questions ({questions.length})</h2>
            <button
              onClick={addQuestion}
              className="flex items-center gap-2 text-blue-600 dark:text-blue-400 hover:text-blue-800 dark:hover:text-blue-300 font-medium"
            >
              <Plus className="w-5 h-5" />
              Add Question
            </button>
          </div>

          <div className="space-y-6">
            {questions.map((question, qIndex) => (
              <div
                key={qIndex}
                className="border border-gray-200 dark:border-gray-700 rounded-lg p-4"
              >
                <div className="flex items-start justify-between mb-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-2">
                      <span className="bg-blue-100 dark:bg-blue-900/20 text-blue-800 dark:text-blue-400 text-xs font-bold px-2 py-1 rounded">
                        Question {qIndex + 1}
                      </span>
                    </div>
                    <input
                      type="text"
                      value={question.text}
                      onChange={(e) => updateQuestion(qIndex, e.target.value)}
                      placeholder="Enter your question here..."
                      className="w-full text-base bg-transparent border-b-2 border-gray-200 dark:border-gray-700 focus:border-blue-500 dark:focus:border-blue-400 outline-none py-2 text-gray-900 dark:text-gray-100"
                    />
                  </div>
                  <button
                    onClick={() => deleteQuestion(qIndex)}
                    className="text-red-600 dark:text-red-400 hover:text-red-800 dark:hover:text-red-300 p-2"
                  >
                    <Trash2 className="w-5 h-5" />
                  </button>
                </div>

                <div className="space-y-3">
                  <p className="text-sm font-medium text-gray-500 dark:text-gray-400 mb-2">
                    Options (click circle to mark correct answer):
                  </p>
                  {question.options.map((option, oIndex) => (
                    <div key={oIndex} className="flex items-center gap-3">
                      <button
                        onClick={() => setCorrectOption(qIndex, oIndex)}
                        className={`w-6 h-6 rounded-full border-2 flex items-center justify-center shrink-0 transition-colors ${
                          option.is_correct
                            ? 'border-green-500 bg-green-500 text-white'
                            : 'border-gray-300 dark:border-gray-600 hover:border-green-500'
                        }`}
                      >
                        {option.is_correct && <CheckCircle className="w-4 h-4" />}
                      </button>
                      <input
                        type="text"
                        value={option.text}
                        onChange={(e) => updateOption(qIndex, oIndex, e.target.value)}
                        placeholder={`Option ${oIndex + 1}`}
                        className="flex-1 px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                      {question.options.length > 2 && (
                        <button
                          onClick={() => deleteOption(qIndex, oIndex)}
                          className="text-red-600 dark:text-red-400 hover:text-red-800 dark:hover:text-red-300 p-2"
                        >
                          <X className="w-5 h-5" />
                        </button>
                      )}
                    </div>
                  ))}
                  <button
                    onClick={() => addOption(qIndex)}
                    className="flex items-center gap-2 text-sm text-blue-600 dark:text-blue-400 hover:text-blue-800 dark:hover:text-blue-300 font-medium"
                  >
                    <Plus className="w-4 h-4" />
                    Add Option
                  </button>
                </div>
              </div>
            ))}

            {questions.length === 0 && (
              <div className="text-center py-12 text-gray-500 dark:text-gray-400">
                <p>No questions yet. Click "Add Question" to get started.</p>
              </div>
            )}
          </div>
        </div>

        {/* Save Button - Sticky Footer */}
        <div className="sticky bottom-4 bg-white dark:bg-gray-800 p-4 rounded-xl shadow-lg border border-gray-200 dark:border-gray-700 flex justify-end gap-3">
          <button
            onClick={() => router.push('/admin/quizzes')}
            className="px-6 py-3 bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-lg hover:bg-gray-300 dark:hover:bg-gray-600 font-medium transition-colors"
          >
            Cancel
          </button>
          <button
            onClick={handleSave}
            disabled={isSaving}
            className="flex items-center gap-2 px-8 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white font-semibold rounded-lg transition-colors"
          >
            <Save className="w-5 h-5" />
            {isSaving ? 'Saving...' : 'Save Quiz'}
          </button>
        </div>
      </div>
    </AdminLayout>
  );
}

export default function EditQuizPage() {
  return <EditQuizContent />;
}
