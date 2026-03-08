"use client";
import { DashboardLayout } from "@/components/layout/DashboardLayout";
import { apiClient } from "@/lib/api";
import { Bell, Check, CheckCheck } from "lucide-react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import type { Notification } from "@/types";
import { timeAgo } from "@/lib/utils";
import toast from "react-hot-toast";

export default function NotificationsPage() {
  const qc = useQueryClient();

  const { data } = useQuery({
    queryKey: ["notifications"],
    queryFn: async () => {
      const { data } = await apiClient.get<{ items: Notification[]; total: number; unread_count: number }>(
        "/notifications?page_size=50"
      );
      return data;
    },
  });

  const markAllMut = useMutation({
    mutationFn: () => apiClient.post("/notifications/read-all"),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["notifications"] });
      toast.success("All notifications marked as read");
    },
  });

  const markOneMut = useMutation({
    mutationFn: (id: number) => apiClient.post(`/notifications/${id}/read`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["notifications"] }),
  });

  return (
    <DashboardLayout>
      <div className="max-w-2xl mx-auto space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Notifications</h1>
            {data?.unread_count ? (
              <p className="text-sm text-brand-600 mt-1">{data.unread_count} unread</p>
            ) : null}
          </div>
          {data?.unread_count ? (
            <button className="btn-secondary text-sm" onClick={() => markAllMut.mutate()}>
              <CheckCheck className="h-4 w-4" /> Mark all read
            </button>
          ) : null}
        </div>

        <div className="card divide-y divide-gray-100">
          {data?.items.length === 0 && (
            <div className="px-6 py-12 text-center">
              <Bell className="h-10 w-10 mx-auto text-gray-300 mb-2" />
              <p className="text-gray-400">No notifications</p>
            </div>
          )}
          {data?.items.map((n) => (
            <div
              key={n.id}
              className={`flex items-start gap-4 px-6 py-4 ${!n.is_read ? "bg-blue-50" : ""}`}
            >
              <div className={`mt-1 h-2 w-2 rounded-full flex-shrink-0 ${!n.is_read ? "bg-brand-600" : "bg-transparent"}`} />
              <div className="flex-1">
                <p className="text-sm font-medium text-gray-900">{n.title}</p>
                <p className="text-sm text-gray-600 mt-0.5">{n.message}</p>
                <p className="text-xs text-gray-400 mt-1">{timeAgo(n.created_at)}</p>
              </div>
              {!n.is_read && (
                <button
                  className="text-gray-400 hover:text-brand-600"
                  onClick={() => markOneMut.mutate(n.id)}
                  title="Mark as read"
                >
                  <Check className="h-4 w-4" />
                </button>
              )}
            </div>
          ))}
        </div>
      </div>
    </DashboardLayout>
  );
}
