"use client";
import { DashboardLayout } from "@/components/layout/DashboardLayout";
import { apiClient } from "@/lib/api";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import type { User, UserRole } from "@/types";
import { Badge } from "@/components/ui/StatusBadge";
import { formatDate } from "@/lib/utils";
import toast from "react-hot-toast";
import { Users } from "lucide-react";

export default function AdminUsersPage() {
  const qc = useQueryClient();

  const { data: users } = useQuery({
    queryKey: ["admin-users"],
    queryFn: async () => {
      const { data } = await apiClient.get<User[]>("/admin/users?limit=100");
      return data;
    },
  });

  const updateMut = useMutation({
    mutationFn: async ({ id, role }: { id: number; role: UserRole }) => {
      const { data } = await apiClient.patch(`/admin/users/${id}`, { role });
      return data;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["admin-users"] });
      toast.success("User updated");
    },
  });

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <Users className="h-6 w-6 text-brand-600" />
          <div>
            <h1 className="text-2xl font-bold text-gray-900">User Management</h1>
            <p className="text-gray-500 text-sm mt-0.5">{users?.length ?? 0} users registered</p>
          </div>
        </div>

        <div className="card overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b border-gray-100">
              <tr>
                <th className="text-left px-6 py-3 font-medium text-gray-600">User</th>
                <th className="text-left px-6 py-3 font-medium text-gray-600">Department</th>
                <th className="text-left px-6 py-3 font-medium text-gray-600">Role</th>
                <th className="text-left px-6 py-3 font-medium text-gray-600">Status</th>
                <th className="text-left px-6 py-3 font-medium text-gray-600">Joined</th>
                <th className="text-left px-6 py-3 font-medium text-gray-600">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {users?.map((u) => (
                <tr key={u.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4">
                    <div>
                      <p className="font-medium text-gray-900">{u.full_name}</p>
                      <p className="text-xs text-gray-400">{u.email}</p>
                    </div>
                  </td>
                  <td className="px-6 py-4 text-gray-600">{u.department ?? "—"}</td>
                  <td className="px-6 py-4"><Badge value={u.role} type="role" /></td>
                  <td className="px-6 py-4">
                    <span className={`text-xs font-medium ${u.is_active ? "text-green-600" : "text-red-500"}`}>
                      {u.is_active ? "Active" : "Inactive"}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-gray-500">{formatDate(u.created_at)}</td>
                  <td className="px-6 py-4">
                    <select
                      className="text-xs border border-gray-200 rounded px-2 py-1 text-gray-700"
                      value={u.role}
                      onChange={(e) => updateMut.mutate({ id: u.id, role: e.target.value as UserRole })}
                    >
                      {["admin", "approver", "reviewer", "employee"].map((r) => (
                        <option key={r} value={r}>{r}</option>
                      ))}
                    </select>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </DashboardLayout>
  );
}
