"use client";
import { DashboardLayout } from "@/components/layout/DashboardLayout";
import { useAuth } from "@/hooks/useAuth";
import { useDocumentStats, useDocuments } from "@/hooks/useDocuments";
import { Badge } from "@/components/ui/StatusBadge";
import { FileText, CheckCircle, Clock, XCircle, FolderOpen, TrendingUp } from "lucide-react";
import { formatDate, formatFileSize, DOC_TYPE_LABELS } from "@/lib/utils";
import Link from "next/link";

function StatCard({ label, value, icon: Icon, color }: { label: string; value: number; icon: React.ElementType; color: string }) {
  return (
    <div className="card p-6 flex items-center gap-4">
      <div className={`p-3 rounded-lg ${color}`}>
        <Icon className="h-6 w-6" />
      </div>
      <div>
        <p className="text-sm text-gray-500">{label}</p>
        <p className="text-2xl font-bold text-gray-900">{value}</p>
      </div>
    </div>
  );
}

export default function DashboardPage() {
  const { user } = useAuth();
  const isEmployee = user?.role === "employee";
  const { data: stats } = useDocumentStats(isEmployee);
  const { data: recentDocs } = useDocuments({ page: 1, page_size: 5, my_documents: isEmployee });

  const byStatus = stats?.by_status ?? {};

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-500 mt-1">Welcome back, {user?.full_name}.</p>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard label="Total Documents" value={stats?.total ?? 0} icon={FileText} color="bg-blue-100 text-blue-600" />
          <StatCard label="Pending Review" value={byStatus.submitted ?? 0} icon={Clock} color="bg-yellow-100 text-yellow-600" />
          <StatCard label="Approved" value={byStatus.approved ?? 0} icon={CheckCircle} color="bg-green-100 text-green-600" />
          <StatCard label="Rejected" value={byStatus.rejected ?? 0} icon={XCircle} color="bg-red-100 text-red-600" />
        </div>

        {/* Status breakdown */}
        <div className="card p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Documents by Status</h2>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
            {Object.entries(byStatus).map(([status, count]) => (
              <div key={status} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <Badge value={status} type="status" />
                <span className="font-semibold text-gray-900">{count}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Recent Documents */}
        <div className="card">
          <div className="px-6 py-4 border-b border-gray-100 flex items-center justify-between">
            <h2 className="text-lg font-semibold text-gray-900">Recent Documents</h2>
            <Link href="/documents" className="text-sm text-brand-600 hover:underline">View all</Link>
          </div>
          <div className="divide-y divide-gray-100">
            {recentDocs?.items.length === 0 && (
              <div className="px-6 py-8 text-center text-gray-400">
                <FolderOpen className="h-10 w-10 mx-auto mb-2 opacity-50" />
                <p>No documents yet.</p>
              </div>
            )}
            {recentDocs?.items.map((doc) => (
              <Link
                key={doc.id}
                href={`/documents/${doc.id}`}
                className="flex items-center gap-4 px-6 py-4 hover:bg-gray-50 transition-colors"
              >
                <div className="p-2 bg-gray-100 rounded-lg">
                  <FileText className="h-5 w-5 text-gray-500" />
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-900 truncate">{doc.title}</p>
                  <p className="text-xs text-gray-500">
                    {DOC_TYPE_LABELS[doc.document_type]} · {formatFileSize(doc.file_size)} · {formatDate(doc.created_at)}
                  </p>
                </div>
                <Badge value={doc.status} type="status" />
              </Link>
            ))}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
