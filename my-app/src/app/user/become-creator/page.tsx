'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';
import { requestRoleChange, getMyRoleRequests, RoleChangeRequest } from '@/lib/api';
import { BookOpen, Send, CheckCircle, XCircle, Clock, AlertCircle, ArrowLeft } from 'lucide-react';

export default function BecomeCreatorPage() {
  const router = useRouter();
  const { user, isLoading: authLoading } = useAuth();
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState<{ type: 'success' | 'error', text: string } | null>(null);
  const [myRequests, setMyRequests] = useState<RoleChangeRequest[]>([]);
  
  const [formData, setFormData] = useState({
    requested_role: 'creator',
    reason: '',
    additional_info: '',
  });

  useEffect(() => {
    if (!authLoading && user) {
      fetchMyRequests();
    }
  }, [user, authLoading]);

  const fetchMyRequests = async () => {
    try {
      const requests = await getMyRoleRequests();
      setMyRequests(requests);
    } catch (error) {
      console.error('Failed to fetch requests:', error);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setMessage(null);

    try {
      await requestRoleChange(formData);
      setMessage({
        type: 'success',
        text: 'Your request has been submitted successfully! An admin will review it soon.',
      });
      setFormData({ requested_role: 'creator', reason: '', additional_info: '' });
      fetchMyRequests();
    } catch (error) {
      setMessage({
        type: 'error',
        text: error instanceof Error ? error.message : 'Failed to submit request',
      });
    } finally {
      setSubmitting(false);
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'pending':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800 dark:bg-yellow-900/20 dark:text-yellow-400">
            <Clock className="w-3 h-3" />
            Pending
          </span>
        );
      case 'approved':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800 dark:bg-green-900/20 dark:text-green-400">
            <CheckCircle className="w-3 h-3" />
            Approved
          </span>
        );
      case 'rejected':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800 dark:bg-red-900/20 dark:text-red-400">
            <XCircle className="w-3 h-3" />
            Rejected
          </span>
        );
      default:
        return null;
    }
  };

  if (authLoading) {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600 dark:text-gray-400">Loading...</p>
        </div>
      </div>
    );
  }

  if (!user) {
    router.push('/login');
    return null;
  }

  if (user.role === 'creator' || user.role === 'admin') {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-12">
        <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-8 text-center">
            <CheckCircle className="w-16 h-16 text-green-600 dark:text-green-400 mx-auto mb-4" />
            <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100 mb-2">
              You're already a {user.role === 'admin' ? 'Admin' : 'Creator'}!
            </h1>
            <p className="text-gray-600 dark:text-gray-400 mb-6">
              You already have {user.role === 'admin' ? 'admin' : 'creator'} privileges and can create quizzes.
            </p>
            <button
              onClick={() => router.push('/admin')}
              className="inline-flex items-center px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              <ArrowLeft className="w-4 h-4 mr-2" />
              Go to Admin Panel
            </button>
          </div>
        </div>
      </div>
    );
  }

  const pendingRequest = myRequests.find(r => r.status === 'pending');

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-12">
      <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <button
            onClick={() => router.back()}
            className="inline-flex items-center text-sm text-gray-600 dark:text-gray-400 hover:text-blue-600 dark:hover:text-blue-400 mb-4"
          >
            <ArrowLeft className="w-4 h-4 mr-1" />
            Back
          </button>
          <div className="flex items-center gap-3 mb-2">
            <div className="w-12 h-12 bg-blue-100 dark:bg-blue-900/20 rounded-lg flex items-center justify-center">
              <BookOpen className="w-6 h-6 text-blue-600 dark:text-blue-400" />
            </div>
            <h1 className="text-3xl font-bold text-gray-900 dark:text-gray-100">
              Become a Creator
            </h1>
          </div>
          <p className="text-gray-600 dark:text-gray-400">
            Request creator privileges to create and manage your own quizzes
          </p>
        </div>

        {/* Current Status */}
        {pendingRequest && (
          <div className="bg-yellow-50 dark:bg-yellow-900/10 border border-yellow-200 dark:border-yellow-800 rounded-lg p-4 mb-6">
            <div className="flex items-start gap-3">
              <Clock className="w-5 h-5 text-yellow-600 dark:text-yellow-400 mt-0.5" />
              <div className="flex-1">
                <h3 className="font-semibold text-yellow-800 dark:text-yellow-400 mb-1">
                  Request Pending Review
                </h3>
                <p className="text-sm text-yellow-700 dark:text-yellow-500">
                  You already have a pending request submitted on{' '}
                  {new Date(pendingRequest.created_at).toLocaleDateString()}.
                  Please wait for an admin to review it.
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Message */}
        {message && (
          <div className={`mb-6 p-4 rounded-lg border ${
            message.type === 'success'
              ? 'bg-green-50 dark:bg-green-900/10 border-green-200 dark:border-green-800'
              : 'bg-red-50 dark:bg-red-900/10 border-red-200 dark:border-red-800'
          }`}>
            <div className="flex items-start gap-3">
              {message.type === 'success' ? (
                <CheckCircle className="w-5 h-5 text-green-600 dark:text-green-400 mt-0.5" />
              ) : (
                <AlertCircle className="w-5 h-5 text-red-600 dark:text-red-400 mt-0.5" />
              )}
              <p className={`text-sm ${
                message.type === 'success'
                  ? 'text-green-800 dark:text-green-400'
                  : 'text-red-800 dark:text-red-400'
              }`}>
                {message.text}
              </p>
            </div>
          </div>
        )}

        <div className="grid gap-6">
          {/* Request Form */}
          {!pendingRequest && (
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-6">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100 mb-4">
                Submit Your Request
              </h2>
              <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                  <label htmlFor="reason" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Why do you want to become a creator? <span className="text-red-500">*</span>
                  </label>
                  <textarea
                    id="reason"
                    rows={4}
                    required
                    minLength={20}
                    maxLength={1000}
                    value={formData.reason}
                    onChange={(e) => setFormData({ ...formData, reason: e.target.value })}
                    className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                    placeholder="Tell us why you want to create quizzes. What will you use it for? (minimum 20 characters)"
                  />
                  <p className="mt-1 text-xs text-gray-500 dark:text-gray-400">
                    {formData.reason.length}/1000 characters (minimum 20)
                  </p>
                </div>

                <div>
                  <label htmlFor="additional_info" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Additional Information <span className="text-gray-400">(optional)</span>
                  </label>
                  <textarea
                    id="additional_info"
                    rows={3}
                    maxLength={2000}
                    value={formData.additional_info}
                    onChange={(e) => setFormData({ ...formData, additional_info: e.target.value })}
                    className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                    placeholder="Any additional information you'd like to share (teaching experience, subject expertise, etc.)"
                  />
                  <p className="mt-1 text-xs text-gray-500 dark:text-gray-400">
                    {formData.additional_info.length}/2000 characters
                  </p>
                </div>

                <button
                  type="submit"
                  disabled={submitting || formData.reason.length < 20}
                  className="w-full flex items-center justify-center gap-2 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors font-medium"
                >
                  <Send className="w-4 h-4" />
                  {submitting ? 'Submitting...' : 'Submit Request'}
                </button>
              </form>
            </div>
          )}

          {/* Request History */}
          {myRequests.length > 0 && (
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-6">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100 mb-4">
                Your Request History
              </h2>
              <div className="space-y-3">
                {myRequests.map((request) => (
                  <div
                    key={request.id}
                    className="border border-gray-200 dark:border-gray-700 rounded-lg p-4"
                  >
                    <div className="flex items-start justify-between mb-2">
                      <div className="flex items-center gap-2">
                        {getStatusBadge(request.status)}
                        <span className="text-xs text-gray-500 dark:text-gray-400">
                          {new Date(request.created_at).toLocaleDateString()}
                        </span>
                      </div>
                    </div>
                    <div className="space-y-2">
                      <div>
                        <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">Reason:</p>
                        <p className="text-sm text-gray-900 dark:text-gray-100">{request.reason}</p>
                      </div>
                      {request.additional_info && (
                        <div>
                          <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">Additional Info:</p>
                          <p className="text-sm text-gray-900 dark:text-gray-100">{request.additional_info}</p>
                        </div>
                      )}
                      {request.review_notes && (
                        <div>
                          <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">Admin Review:</p>
                          <p className="text-sm text-gray-900 dark:text-gray-100 italic">{request.review_notes}</p>
                        </div>
                      )}
                      {request.reviewed_at && (
                        <p className="text-xs text-gray-500 dark:text-gray-400">
                          Reviewed on: {new Date(request.reviewed_at).toLocaleDateString()}
                        </p>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Info Cards */}
          <div className="grid md:grid-cols-2 gap-4">
            <div className="bg-blue-50 dark:bg-blue-900/10 border border-blue-200 dark:border-blue-800 rounded-lg p-4">
              <h3 className="font-semibold text-blue-800 dark:text-blue-400 mb-2">
                What Creators Can Do
              </h3>
              <ul className="space-y-1 text-sm text-blue-700 dark:text-blue-500">
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 mt-0.5 shrink-0" />
                  Create unlimited quizzes
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 mt-0.5 shrink-0" />
                  Use AI to generate questions
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 mt-0.5 shrink-0" />
                  Manage and edit your quizzes
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 mt-0.5 shrink-0" />
                  View quiz analytics
                </li>
              </ul>
            </div>

            <div className="bg-purple-50 dark:bg-purple-900/10 border border-purple-200 dark:border-purple-800 rounded-lg p-4">
              <h3 className="font-semibold text-purple-800 dark:text-purple-400 mb-2">
                Review Process
              </h3>
              <ul className="space-y-1 text-sm text-purple-700 dark:text-purple-500">
                <li className="flex items-start gap-2">
                  <Clock className="w-4 h-4 mt-0.5 shrink-0" />
                  Admin reviews your request
                </li>
                <li className="flex items-start gap-2">
                  <Clock className="w-4 h-4 mt-0.5 shrink-0" />
                  Usually reviewed within 24-48 hours
                </li>
                <li className="flex items-start gap-2">
                  <Clock className="w-4 h-4 mt-0.5 shrink-0" />
                  You'll be notified of the decision
                </li>
                <li className="flex items-start gap-2">
                  <Clock className="w-4 h-4 mt-0.5 shrink-0" />
                  Can reapply if rejected
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
