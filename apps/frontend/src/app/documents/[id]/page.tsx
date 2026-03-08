"use client";
import { use, useState } from "react";
import { DashboardLayout } from "@/components/layout/DashboardLayout";
import { useDocument, useTransitionDocument, useDownloadDocument } from "@/hooks/useDocuments";
import { Badge } from "@/components/ui/StatusBadge";
import { useAuth } from "@/hooks/useAuth";
import { apiClient } from "@/lib/api";
import {
  Download, ChevronLeft, Loader2, Send, MessageSquare,
  User, Clock, CheckCircle, XCircle, Archive, RefreshCw,
} from "lucide-react";
import Link from "next/link";
import { formatDateTime, formatFileSize, DOC_TYPE_LABELS, timeAgo } from "@/lib/utils";
import toast from "react-hot-toast";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import type { Comment, WorkflowTransition } from "@/types";

export default function DocumentDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const docId = parseInt(id);
  const { user } = useAuth();
  const qc = useQueryClient();
  const { data: doc, isLoading } = useDocument(docId);
  const transitionMut = useTransitionDocument();
  const downloadMut = useDownloadDocument();

  const [commentText, setCommentText] = useState("");
  const [isSubmittingComment, setIsSubmittingComment] = useState(false);

  const { data: comments } = useQuery({
    queryKey: ["comments", docId],
    queryFn: async () => {
      const { data } = await apiClient.get<Comment[]>(`/documents/${docId}/comments`);
      return data;
    },
    enabled: !!docId,
  });

  const { data: history } = useQuery({
    queryKey: ["workflow-history", docId],
    queryFn: async () => {
      const { data } = await apiClient.get<WorkflowTransition[]>(`/documents/${docId}/workflow/history`);
      return data;
    },
    enabled: !!docId,
  });

  const { data: allowedTransitions } = useQuery({
    queryKey: ["allowed-transitions", docId],
    queryFn: async () => {
      const { data } = await apiClient.get<{ allowed_transitions: string[] }>(`/documents/${docId}/workflow/allowed-transitions`);
      return data.allowed_transitions;
    },
    enabled: !!docId,
  });

  async function handleTransition(toStatus: string, comment?: string) {
    try {
      await transitionMut.mutateAsync({ documentId: docId, toStatus, comment });
      qc.invalidateQueries({ queryKey: ["workflow-history", docId] });
      qc.invalidateQueries({ queryKey: ["allowed-transitions", docId] });
      toast.success(`Status updated to ${toStatus.replace("_", " ")}`);
    } catch {
      toast.error("Failed to update status");
    }
  }

  async function addComment() {
    if (!commentText.trim()) return;
    setIsSubmittingComment(true);
    try {
      await apiClient.post(`/documents/${docId}/comments`, { content: commentText });
      setCommentText("");
      qc.invalidateQueries({ queryKey: ["comments", docId] });
      toast.success("Comment added");
    } catch {
      toast.error("Failed to add comment");
    } finally {
      setIsSubmittingComment(false);
    }
  }

  if (isLoading) {
    return <DashboardLayout><div className="flex justify-center py-20"><Loader2 className="h-8 w-8 animate-spin text-brand-600" /></div></DashboardLayout>;
  }

  if (!doc) {
    return <DashboardLayout><div className="text-center py-20 text-gray-400">Document not found.</div></DashboardLayout>;
  }

  const TRANSITION_LABELS: Record<string, { label: string; icon: React.ElementType; className: string }> = {
    submitted: { label: "Submit for Review", icon: Send, className: "btn-primary" },
    under_review: { label: "Start Review", icon: RefreshCw, className: "btn-secondary" },
    approved: { label: "Approve", icon: CheckCircle, className: "bg-green-600 text-white btn-primary hover:bg-green-700" },
    rejected: { label: "Reject", icon: XCircle, className: "btn-danger" },
    archived: { label: "Archive", icon: Archive, className: "btn-secondary" },
    draft: { label: "Return to Draft", icon: RefreshCw, className: "btn-secondary" },
  };

  return (
    <DashboardLayout>
      <div className="max-w-5xl mx-auto space-y-6">
        {/* Back */}
        <Link href="/documents" className="inline-flex items-center gap-1 text-sm text-gray-500 hover:text-gray-900">
          <ChevronLeft className="h-4 w-4" /> Back to Documents
        </Link>

        {/* Header */}
        <div className="card p-6">
          <div className="flex items-start justify-between gap-4 flex-wrap">
            <div>
              <h1 className="text-xl font-bold text-gray-900">{doc.title}</h1>
              <p className="text-sm text-gray-500 mt-1">
                {DOC_TYPE_LABELS[doc.document_type]} · {doc.department ?? "No department"} · Uploaded {timeAgo(doc.created_at)}
              </p>
            </div>
            <div className="flex items-center gap-2 flex-wrap">
              <Badge value={doc.status} type="status" />
              <Badge value={doc.priority} type="priority" />
            </div>
          </div>

          {doc.description && <p className="mt-3 text-sm text-gray-600">{doc.description}</p>}

          {doc.tags.length > 0 && (
            <div className="flex gap-2 mt-3 flex-wrap">
              {doc.tags.map((tag) => (
                <span key={tag} className="px-2 py-0.5 bg-gray-100 text-gray-600 rounded text-xs">{tag}</span>
              ))}
            </div>
          )}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Workflow Actions */}
            {allowedTransitions && allowedTransitions.length > 0 && (
              <div className="card p-5">
                <h2 className="text-base font-semibold text-gray-900 mb-3">Actions</h2>
                <div className="flex flex-wrap gap-2">
                  {allowedTransitions.map((status) => {
                    const conf = TRANSITION_LABELS[status];
                    if (!conf) return null;
                    const Icon = conf.icon;
                    return (
                      <button
                        key={status}
                        onClick={() => handleTransition(status)}
                        disabled={transitionMut.isPending}
                        className={`inline-flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors ${conf.className}`}
                      >
                        <Icon className="h-4 w-4" />
                        {conf.label}
                      </button>
                    );
                  })}
                </div>
              </div>
            )}

            {/* Extracted Metadata */}
            {doc.metadata_extracted && Object.keys(doc.extracted_metadata).length > 0 && (
              <div className="card p-5">
                <h2 className="text-base font-semibold text-gray-900 mb-3">Extracted Metadata</h2>
                <dl className="grid grid-cols-2 gap-x-4 gap-y-2">
                  {Object.entries(doc.extracted_metadata).map(([k, v]) => (
                    <div key={k}>
                      <dt className="text-xs font-medium text-gray-500 capitalize">{k.replace(/_/g, " ")}</dt>
                      <dd className="text-sm text-gray-900">{String(v)}</dd>
                    </div>
                  ))}
                </dl>
              </div>
            )}

            {/* Comments */}
            <div className="card p-5">
              <h2 className="text-base font-semibold text-gray-900 mb-4">Comments</h2>
              <div className="space-y-4 mb-4 max-h-80 overflow-y-auto">
                {comments?.length === 0 && (
                  <p className="text-sm text-gray-400 text-center py-4">No comments yet.</p>
                )}
                {comments?.map((c) => (
                  <div key={c.id} className="flex gap-3">
                    <div className="h-8 w-8 rounded-full bg-gray-200 flex items-center justify-center text-sm font-bold text-gray-600 flex-shrink-0">
                      {c.author.full_name.charAt(0)}
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center gap-2">
                        <span className="text-sm font-medium text-gray-900">{c.author.full_name}</span>
                        <span className="text-xs text-gray-400">{timeAgo(c.created_at)}</span>
                        {c.is_internal && <span className="text-xs bg-orange-100 text-orange-600 px-1.5 py-0.5 rounded">Internal</span>}
                      </div>
                      <p className="text-sm text-gray-600 mt-1">{c.content}</p>
                    </div>
                  </div>
                ))}
              </div>
              <div className="flex gap-2 border-t pt-4">
                <textarea
                  value={commentText}
                  onChange={(e) => setCommentText(e.target.value)}
                  rows={2}
                  className="input-field flex-1 resize-none"
                  placeholder="Add a comment..."
                />
                <button
                  onClick={addComment}
                  disabled={isSubmittingComment || !commentText.trim()}
                  className="btn-primary self-end"
                >
                  {isSubmittingComment ? <Loader2 className="h-4 w-4 animate-spin" /> : <MessageSquare className="h-4 w-4" />}
                </button>
              </div>
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-4">
            {/* File Info */}
            <div className="card p-5">
              <h3 className="text-sm font-semibold text-gray-900 mb-3">File Information</h3>
              <dl className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <dt className="text-gray-500">File name</dt>
                  <dd className="text-gray-900 font-medium text-right truncate max-w-32" title={doc.file_name}>{doc.file_name}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-gray-500">Size</dt>
                  <dd className="text-gray-900">{formatFileSize(doc.file_size)}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-gray-500">Type</dt>
                  <dd className="text-gray-900 uppercase">{doc.file_type}</dd>
                </div>
              </dl>
              <button
                className="btn-secondary w-full mt-4"
                onClick={() => downloadMut.mutate(docId)}
                disabled={downloadMut.isPending}
              >
                <Download className="h-4 w-4" />
                Download
              </button>
            </div>

            {/* People */}
            <div className="card p-5">
              <h3 className="text-sm font-semibold text-gray-900 mb-3">People</h3>
              <div className="space-y-3 text-sm">
                <div className="flex items-center gap-2">
                  <User className="h-4 w-4 text-gray-400" />
                  <div>
                    <p className="text-xs text-gray-400">Owner</p>
                    <p className="text-gray-900">{doc.owner.full_name}</p>
                  </div>
                </div>
                {doc.assigned_reviewer && (
                  <div className="flex items-center gap-2">
                    <User className="h-4 w-4 text-gray-400" />
                    <div>
                      <p className="text-xs text-gray-400">Reviewer</p>
                      <p className="text-gray-900">{doc.assigned_reviewer.full_name}</p>
                    </div>
                  </div>
                )}
                {doc.assigned_approver && (
                  <div className="flex items-center gap-2">
                    <User className="h-4 w-4 text-gray-400" />
                    <div>
                      <p className="text-xs text-gray-400">Approver</p>
                      <p className="text-gray-900">{doc.assigned_approver.full_name}</p>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Workflow History */}
            <div className="card p-5">
              <h3 className="text-sm font-semibold text-gray-900 mb-3">Workflow History</h3>
              <div className="space-y-3">
                {history?.map((h) => (
                  <div key={h.id} className="flex gap-2 text-sm">
                    <Clock className="h-4 w-4 text-gray-300 flex-shrink-0 mt-0.5" />
                    <div>
                      <p className="text-gray-700">
                        <span className="font-medium">{h.performed_by.full_name}</span>
                        {" → "}<Badge value={h.to_status} type="status" className="ml-1" />
                      </p>
                      {h.comment && <p className="text-gray-400 text-xs mt-0.5">{h.comment}</p>}
                      <p className="text-gray-400 text-xs">{timeAgo(h.created_at)}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
