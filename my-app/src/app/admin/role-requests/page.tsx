'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';
import {
  getPendingRoleRequests,
  getAllRoleRequests,
  reviewRoleRequest,
  RoleChangeRequest,
} from '@/lib/api';
import {
  CheckCircle,
  XCircle,
  Clock,
  Users,
  FileText,
  AlertCircle,
  ArrowLeft,
  Search,
  Filter,
} from 'lucide-react';

type TabType = 'pending' | 'all';
type ReviewStatus = 'approved' | 'rejected';

export default function AdminRoleRequestsPage() {
  const router = useRouter();
  const { user, isLoading: authLoading } = useAuth();
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState<number | null>(null);
  const [activeTab, setActiveTab] = useState<TabType>('pending');
  const [requests, setRequests] = useState<RoleChangeRequest[]>([]);
  const [selectedRequest, setSelectedRequest] = useState<RoleChangeRequest | null>(null);
  const [reviewNotes, setReviewNotes] = useState('');
  const [message, setMessage] = useState<{ type: 'success' | 'error', text: string } | null>(null);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    if (!authLoading && user?.role === 'admin') {
      fetchRequests();
    } else if (!authLoading && user?.role !== 'admin') {
      router.push('/access-denied');
    }
  }, [user, authLoading, activeTab]);

  const fetchRequests = async () => {
    setLoading(true);
    try {
      let data: RoleChangeRequest[];
      if (activeTab === 'pending') {
        data = await getPendingRoleRequests();
      } else {
        data = await getAllRoleRequests();
      }
      setRequests(data);
    } catch (error) {
      console.error('Failed to fetch requests:', error);
      setMessage({ type: 'error', text: 'Failed to load requests' });
    } finally {
      setLoading(false);
    }
  };

  const handleReview = async (requestId: number, status: ReviewStatus) => {
    if (!reviewNotes.trim() && status === 'rejected') {
      setMessage({ type: 'error', text: 'Please provide a reason for rejection' });
      return;
    }

    setSubmitting(requestId);
    setMessage(null);

    try {
      await reviewRoleRequest(requestId, { status, review_notes: reviewNotes || undefined });
      setMessage({
        type: 'success',
        text: `Request ${status} successfully!`,
      });
      setSelectedRequest(null);
      setReviewNotes('');
      fetchRequests();
    } catch (error) {
      setMessage({
        type: 'error',
        text: error instanceof Error ? error.message : 'Failed to review request',
      });
    } finally {
      setSubmitting(null);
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

  const filteredRequests = requests.filter((req) => {
    if (!searchTerm) return req;
    const searchLower = searchTerm.toLowerCase();
    return (
      req.username?.toLowerCase().includes(searchLower) ||
      req.email?.toLowerCase().includes(searchLower) ||
      req.reason.toLowerCase().includes(searchLower)
    );
  });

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

  const pendingCount = requests.filter((r) => r.status === 'pending').length;

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <button
            onClick={() => router.back()}
            className="inline-flex items-center text-sm text-gray-600 dark:text-gray-400 hover:text-blue-600 dark:hover:text-blue-400 mb-4"
          >
            <ArrowLeft className="w-4 h-4 mr-1" />
            Back
          </button>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 bg-blue-100 dark:bg-blue-900/20 rounded-lg flex items-center justify-center">
                <Users className="w-6 h-6 text-blue-600 dark:text-blue-400" />
              </div>
              <div>
                <h1 className="text-3xl font-bold text-gray-900 dark:text-gray-100">
                  Role Change Requests
                </h1>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  Review and approve creator requests
                </p>
              </div>
            </div>
            {pendingCount > 0 && (
              <div className="bg-yellow-100 dark:bg-yellow-900/20 px-4 py-2 rounded-lg">
                <div className="flex items-center gap-2">
                  <Clock className="w-5 h-5 text-yellow-600 dark:text-yellow-400" />
                  <span className="font-semibold text-yellow-800 dark:text-yellow-400">
                    {pendingCount} Pending
                  </span>
                </div>
              </div>
            )}
          </div>
        </div>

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

        <div className="grid lg:grid-cols-3 gap-6">
          {/* Requests List */}
          <div className="lg:col-span-2 space-y-4">
            {/* Tabs & Search */}
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-4">
              <div className="flex items-center justify-between mb-4">
                <div className="flex gap-2">
                  <button
                    onClick={() => setActiveTab('pending')}
                    className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                      activeTab === 'pending'
                        ? 'bg-blue-600 text-white'
                        : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
                    }`}
                  >
                    Pending
                  </button>
                  <button
                    onClick={() => setActiveTab('all')}
                    className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                      activeTab === 'all'
                        ? 'bg-blue-600 text-white'
                        : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
                    }`}
                  >
                    All Requests
                  </button>
                </div>
              </div>
              <div className="relative">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                <input
                  type="text"
                  placeholder="Search by username, email, or reason..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="w-full pl-10 pr-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
            </div>

            {/* Requests */}
            {loading ? (
              <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-8 text-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
                <p className="mt-4 text-gray-600 dark:text-gray-400">Loading requests...</p>
              </div>
            ) : filteredRequests.length === 0 ? (
              <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-8 text-center">
                <FileText className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-600 dark:text-gray-400">
                  {activeTab === 'pending'
                    ? 'No pending requests'
                    : 'No requests found'}
                </p>
              </div>
            ) : (
              filteredRequests.map((request) => (
                <div
                  key={request.id}
                  onClick={() => setSelectedRequest(request)}
                  className={`bg-white dark:bg-gray-800 rounded-lg shadow-sm p-4 cursor-pointer transition-all hover:shadow-md border-2 ${
                    selectedRequest?.id === request.id
                      ? 'border-blue-500'
                      : 'border-transparent hover:border-gray-200 dark:hover:border-gray-700'
                  }`}
                >
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 bg-blue-100 dark:bg-blue-900/20 rounded-full flex items-center justify-center text-blue-600 dark:text-blue-400 font-semibold">
                        {request.username?.charAt(0).toUpperCase() || 'U'}
                      </div>
                      <div>
                        <h3 className="font-semibold text-gray-900 dark:text-gray-100">
                          {request.username || 'Unknown'}
                        </h3>
                        <p className="text-sm text-gray-600 dark:text-gray-400">
                          {request.email}
                        </p>
                      </div>
                    </div>
                    {getStatusBadge(request.status)}
                  </div>
                  <p className="text-sm text-gray-700 dark:text-gray-300 line-clamp-2 mb-2">
                    {request.reason}
                  </p>
                  <div className="flex items-center gap-4 text-xs text-gray-500 dark:text-gray-400">
                    <span>Requested: {new Date(request.created_at).toLocaleDateString()}</span>
                    {request.reviewed_at && (
                      <span>Reviewed: {new Date(request.reviewed_at).toLocaleDateString()}</span>
                    )}
                  </div>
                </div>
              ))
            )}
          </div>

          {/* Review Panel */}
          <div className="lg:col-span-1">
            {selectedRequest ? (
              <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-6 sticky top-4">
                <div className="mb-4">
                  <div className="flex items-center gap-3 mb-3">
                    <div className="w-12 h-12 bg-blue-100 dark:bg-blue-900/20 rounded-full flex items-center justify-center text-blue-600 dark:text-blue-400 font-semibold text-lg">
                      {selectedRequest.username?.charAt(0).toUpperCase() || 'U'}
                    </div>
                    <div>
                      <h3 className="font-semibold text-gray-900 dark:text-gray-100">
                        {selectedRequest.username || 'Unknown'}
                      </h3>
                      <p className="text-sm text-gray-600 dark:text-gray-400">
                        {selectedRequest.email}
                      </p>
                    </div>
                  </div>
                  {getStatusBadge(selectedRequest.status)}
                </div>

                <div className="space-y-4 mb-6">
                  <div>
                    <label className="text-xs font-medium text-gray-500 dark:text-gray-400">
                      Current Role
                    </label>
                    <p className="text-sm text-gray-900 dark:text-gray-100 capitalize">
                      {selectedRequest.current_role}
                    </p>
                  </div>
                  <div>
                    <label className="text-xs font-medium text-gray-500 dark:text-gray-400">
                      Requested Role
                    </label>
                    <p className="text-sm text-gray-900 dark:text-gray-100 capitalize">
                      {selectedRequest.requested_role}
                    </p>
                  </div>
                  <div>
                    <label className="text-xs font-medium text-gray-500 dark:text-gray-400">
                      Reason
                    </label>
                    <p className="text-sm text-gray-900 dark:text-gray-100 mt-1">
                      {selectedRequest.reason}
                    </p>
                  </div>
                  {selectedRequest.additional_info && (
                    <div>
                      <label className="text-xs font-medium text-gray-500 dark:text-gray-400">
                        Additional Info
                      </label>
                      <p className="text-sm text-gray-900 dark:text-gray-100 mt-1">
                        {selectedRequest.additional_info}
                      </p>
                    </div>
                  )}
                  {selectedRequest.review_notes && (
                    <div>
                      <label className="text-xs font-medium text-gray-500 dark:text-gray-400">
                        Admin Review Notes
                      </label>
                      <p className="text-sm text-gray-900 dark:text-gray-100 mt-1 italic">
                        {selectedRequest.review_notes}
                      </p>
                    </div>
                  )}
                  <div className="pt-4 border-t border-gray-200 dark:border-gray-700">
                    <p className="text-xs text-gray-500 dark:text-gray-400">
                      Requested: {new Date(selectedRequest.created_at).toLocaleString()}
                    </p>
                    {selectedRequest.reviewed_at && (
                      <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                        Reviewed: {new Date(selectedRequest.reviewed_at).toLocaleString()}
                      </p>
                    )}
                  </div>
                </div>

                {selectedRequest.status === 'pending' ? (
                  <div className="space-y-3">
                    <div>
                      <label htmlFor="review_notes" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                        Review Notes
                      </label>
                      <textarea
                        id="review_notes"
                        rows={3}
                        value={reviewNotes}
                        onChange={(e) => setReviewNotes(e.target.value)}
                        className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                        placeholder="Add notes about your decision..."
                      />
                    </div>
                    <div className="grid grid-cols-2 gap-3">
                      <button
                        onClick={() => handleReview(selectedRequest.id, 'approved')}
                        disabled={submitting === selectedRequest.id}
                        className="flex items-center justify-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors font-medium"
                      >
                        <CheckCircle className="w-4 h-4" />
                        {submitting === selectedRequest.id ? 'Processing...' : 'Approve'}
                      </button>
                      <button
                        onClick={() => handleReview(selectedRequest.id, 'rejected')}
                        disabled={submitting === selectedRequest.id}
                        className="flex items-center justify-center gap-2 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors font-medium"
                      >
                        <XCircle className="w-4 h-4" />
                        {submitting === selectedRequest.id ? 'Processing...' : 'Reject'}
                      </button>
                    </div>
                  </div>
                ) : (
                  <div className="bg-gray-50 dark:bg-gray-700 rounded-lg p-4 text-center">
                    <p className="text-sm text-gray-600 dark:text-gray-400">
                      This request has been {selectedRequest.status}
                    </p>
                  </div>
                )}
              </div>
            ) : (
              <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-8 text-center sticky top-4">
                <FileText className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-600 dark:text-gray-400">
                  Select a request to review
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
