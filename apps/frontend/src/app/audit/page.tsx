"use client";
import { useState } from "react";
import { DashboardLayout } from "@/components/layout/DashboardLayout";
import { apiClient } from "@/lib/api";
import { useQuery } from "@tanstack/react-query";
import type { AuditLog } from "@/types";
import { formatDateTime } from "@/lib/utils";
import { Shield } from "lucide-react";

export default function AuditPage() {
  const [page, setPage] = useState(1);

  const { data } = useQuery({
    queryKey: ["audit-logs", page],
    queryFn: async () => {
      const { data } = await apiClient.get<{ items: AuditLog[]; total: number; page: number; page_size: number }>(
        `/audit?page=${page}&page_size=20`
      );
      return data;
    },
  });

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <Shield className="h-6 w-6 text-brand-600" />
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Audit Logs</h1>
            <p className="text-gray-500 text-sm mt-0.5">Immutable record of all system actions</p>
          </div>
        </div>

        <div className="card overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b border-gray-100">
              <tr>
                <th className="text-left px-6 py-3 font-medium text-gray-600">Action</th>
                <th className="text-left px-6 py-3 font-medium text-gray-600">User</th>
                <th className="text-left px-6 py-3 font-medium text-gray-600">Description</th>
                <th className="text-left px-6 py-3 font-medium text-gray-600">IP</th>
                <th className="text-left px-6 py-3 font-medium text-gray-600">Timestamp</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {data?.items.map((log) => (
                <tr key={log.id} className="hover:bg-gray-50">
                  <td className="px-6 py-3">
                    <code className="text-xs bg-gray-100 px-2 py-0.5 rounded">{log.action}</code>
                  </td>
                  <td className="px-6 py-3 text-gray-700">{log.user?.full_name ?? "System"}</td>
                  <td className="px-6 py-3 text-gray-600 max-w-xs truncate">{log.description}</td>
                  <td className="px-6 py-3 text-gray-500 font-mono text-xs">{log.ip_address ?? "—"}</td>
                  <td className="px-6 py-3 text-gray-500">{formatDateTime(log.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {data && (
            <div className="px-6 py-3 border-t border-gray-100 flex items-center justify-between text-sm text-gray-500">
              <span>Total: {data.total}</span>
              <div className="flex gap-2">
                <button className="btn-secondary py-1" disabled={page <= 1} onClick={() => setPage(p => p - 1)}>Prev</button>
                <button className="btn-secondary py-1" disabled={data.items.length < 20} onClick={() => setPage(p => p + 1)}>Next</button>
              </div>
            </div>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
