"use client";
import { useState } from "react";
import { DashboardLayout } from "@/components/layout/DashboardLayout";
import { useDocuments } from "@/hooks/useDocuments";
import { Badge } from "@/components/ui/StatusBadge";
import { useAuth } from "@/hooks/useAuth";
import { Plus, Search, FileText, FolderOpen, ChevronLeft, ChevronRight } from "lucide-react";
import Link from "next/link";
import { formatDate, formatFileSize, DOC_TYPE_LABELS } from "@/lib/utils";
import type { DocumentStatus, DocumentType, Priority } from "@/types";

export default function DocumentsPage() {
  const { user } = useAuth();
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState<DocumentStatus | "">("");
  const [docType, setDocType] = useState<DocumentType | "">("");

  const { data, isLoading } = useDocuments({
    page,
    page_size: 20,
    search: search || undefined,
    status: status || undefined,
    document_type: docType || undefined,
    my_documents: user?.role === "employee",
  });

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Documents</h1>
            <p className="text-gray-500 mt-1">
              {data?.total ?? 0} document{data?.total !== 1 ? "s" : ""}
            </p>
          </div>
          <Link href="/documents/upload" className="btn-primary">
            <Plus className="h-4 w-4" />
            Upload Document
          </Link>
        </div>

        {/* Filters */}
        <div className="card p-4 flex flex-wrap gap-3">
          <div className="relative flex-1 min-w-48">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input
              type="text"
              placeholder="Search documents..."
              className="input-field pl-9"
              value={search}
              onChange={(e) => { setSearch(e.target.value); setPage(1); }}
            />
          </div>
          <select
            className="input-field w-44"
            value={status}
            onChange={(e) => { setStatus(e.target.value as DocumentStatus); setPage(1); }}
          >
            <option value="">All Statuses</option>
            {["draft", "submitted", "under_review", "approved", "rejected", "archived"].map((s) => (
              <option key={s} value={s}>{s.replace("_", " ")}</option>
            ))}
          </select>
          <select
            className="input-field w-48"
            value={docType}
            onChange={(e) => { setDocType(e.target.value as DocumentType); setPage(1); }}
          >
            <option value="">All Types</option>
            {Object.entries(DOC_TYPE_LABELS).map(([k, v]) => (
              <option key={k} value={k}>{v}</option>
            ))}
          </select>
        </div>

        {/* Table */}
        <div className="card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 border-b border-gray-100">
                <tr>
                  <th className="text-left px-6 py-3 font-medium text-gray-600">Document</th>
                  <th className="text-left px-6 py-3 font-medium text-gray-600">Type</th>
                  <th className="text-left px-6 py-3 font-medium text-gray-600">Status</th>
                  <th className="text-left px-6 py-3 font-medium text-gray-600">Priority</th>
                  <th className="text-left px-6 py-3 font-medium text-gray-600">Owner</th>
                  <th className="text-left px-6 py-3 font-medium text-gray-600">Date</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {isLoading && (
                  <tr><td colSpan={6} className="px-6 py-8 text-center text-gray-400">Loading...</td></tr>
                )}
                {!isLoading && data?.items.length === 0 && (
                  <tr>
                    <td colSpan={6} className="px-6 py-12 text-center">
                      <FolderOpen className="h-10 w-10 mx-auto text-gray-300 mb-2" />
                      <p className="text-gray-400">No documents found</p>
                    </td>
                  </tr>
                )}
                {data?.items.map((doc) => (
                  <tr key={doc.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4">
                      <Link href={`/documents/${doc.id}`} className="flex items-center gap-3 group">
                        <FileText className="h-5 w-5 text-gray-400 group-hover:text-brand-600" />
                        <div>
                          <p className="font-medium text-gray-900 group-hover:text-brand-600">{doc.title}</p>
                          <p className="text-xs text-gray-400">{doc.file_name} · {formatFileSize(doc.file_size)}</p>
                        </div>
                      </Link>
                    </td>
                    <td className="px-6 py-4 text-gray-600">{DOC_TYPE_LABELS[doc.document_type]}</td>
                    <td className="px-6 py-4"><Badge value={doc.status} type="status" /></td>
                    <td className="px-6 py-4"><Badge value={doc.priority} type="priority" /></td>
                    <td className="px-6 py-4 text-gray-600">{doc.owner.full_name}</td>
                    <td className="px-6 py-4 text-gray-500">{formatDate(doc.created_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          {data && data.total_pages > 1 && (
            <div className="px-6 py-4 border-t border-gray-100 flex items-center justify-between">
              <p className="text-sm text-gray-500">
                Page {data.page} of {data.total_pages}
              </p>
              <div className="flex gap-2">
                <button
                  className="btn-secondary py-1.5"
                  disabled={page <= 1}
                  onClick={() => setPage(p => p - 1)}
                >
                  <ChevronLeft className="h-4 w-4" />
                </button>
                <button
                  className="btn-secondary py-1.5"
                  disabled={page >= data.total_pages}
                  onClick={() => setPage(p => p + 1)}
                >
                  <ChevronRight className="h-4 w-4" />
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
