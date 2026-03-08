import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "@/lib/api";
import type { Document, PaginatedDocuments, DashboardStats } from "@/types";

export function useDocuments(params: Record<string, unknown> = {}) {
  return useQuery({
    queryKey: ["documents", params],
    queryFn: async () => {
      const { data } = await apiClient.get<PaginatedDocuments>("/documents", { params });
      return data;
    },
  });
}

export function useDocument(id: number) {
  return useQuery({
    queryKey: ["documents", id],
    queryFn: async () => {
      const { data } = await apiClient.get<Document>(`/documents/${id}`);
      return data;
    },
    enabled: !!id,
  });
}

export function useDocumentStats(myDocuments = false) {
  return useQuery({
    queryKey: ["document-stats", myDocuments],
    queryFn: async () => {
      const { data } = await apiClient.get<DashboardStats>("/documents/stats", {
        params: { my_documents: myDocuments },
      });
      return data;
    },
  });
}

export function useTransitionDocument() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({
      documentId,
      toStatus,
      comment,
    }: {
      documentId: number;
      toStatus: string;
      comment?: string;
    }) => {
      const { data } = await apiClient.post(`/documents/${documentId}/workflow/transition`, {
        to_status: toStatus,
        comment,
      });
      return data;
    },
    onSuccess: (_, { documentId }) => {
      queryClient.invalidateQueries({ queryKey: ["documents", documentId] });
      queryClient.invalidateQueries({ queryKey: ["documents"] });
      queryClient.invalidateQueries({ queryKey: ["document-stats"] });
    },
  });
}

export function useDownloadDocument() {
  return useMutation({
    mutationFn: async (documentId: number) => {
      const { data } = await apiClient.get<{ download_url: string; file_name: string }>(
        `/documents/${documentId}/download`
      );
      return data;
    },
    onSuccess: ({ download_url, file_name }) => {
      const a = document.createElement("a");
      a.href = download_url;
      a.download = file_name;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
    },
  });
}
