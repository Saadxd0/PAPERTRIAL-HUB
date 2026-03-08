"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { DashboardLayout } from "@/components/layout/DashboardLayout";
import { useForm } from "react-hook-form";
import { apiClient } from "@/lib/api";
import { Upload, FileText, X, Loader2 } from "lucide-react";
import toast from "react-hot-toast";
import { DOC_TYPE_LABELS } from "@/lib/utils";

interface UploadForm {
  title: string;
  document_type: string;
  priority: string;
  department: string;
  description: string;
  tags: string;
}

export default function UploadPage() {
  const router = useRouter();
  const [file, setFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const { register, handleSubmit, formState: { errors } } = useForm<UploadForm>({
    defaultValues: { priority: "medium", document_type: "other" },
  });

  async function onSubmit(values: UploadForm) {
    if (!file) { toast.error("Please select a file"); return; }
    setIsUploading(true);

    const formData = new FormData();
    formData.append("file", file);
    formData.append("title", values.title);
    formData.append("document_type", values.document_type);
    formData.append("priority", values.priority);
    if (values.department) formData.append("department", values.department);
    if (values.description) formData.append("description", values.description);
    if (values.tags) formData.append("tags", values.tags);

    try {
      const { data } = await apiClient.post("/documents", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      toast.success("Document uploaded successfully!");
      router.push(`/documents/${data.id}`);
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ?? "Upload failed";
      toast.error(msg);
    } finally {
      setIsUploading(false);
    }
  }

  return (
    <DashboardLayout>
      <div className="max-w-2xl mx-auto space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Upload Document</h1>
          <p className="text-gray-500 mt-1">Add a new document to the system</p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
          {/* File Drop */}
          <div className="card p-6">
            <h2 className="text-base font-semibold text-gray-900 mb-4">File</h2>
            {!file ? (
              <label className="flex flex-col items-center justify-center h-40 border-2 border-dashed border-gray-300 rounded-lg cursor-pointer hover:border-brand-500 hover:bg-blue-50 transition-colors">
                <Upload className="h-8 w-8 text-gray-400 mb-2" />
                <span className="text-sm text-gray-500">Click to upload or drag & drop</span>
                <span className="text-xs text-gray-400 mt-1">PDF, DOCX, PNG, JPG up to 50MB</span>
                <input
                  type="file"
                  className="hidden"
                  accept=".pdf,.docx,.doc,.png,.jpg,.jpeg,.tiff"
                  onChange={(e) => setFile(e.target.files?.[0] ?? null)}
                />
              </label>
            ) : (
              <div className="flex items-center gap-3 p-3 bg-blue-50 rounded-lg border border-blue-200">
                <FileText className="h-6 w-6 text-brand-600 flex-shrink-0" />
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-900 truncate">{file.name}</p>
                  <p className="text-xs text-gray-500">{(file.size / 1024).toFixed(1)} KB</p>
                </div>
                <button type="button" onClick={() => setFile(null)} className="text-gray-400 hover:text-gray-600">
                  <X className="h-5 w-5" />
                </button>
              </div>
            )}
          </div>

          {/* Metadata */}
          <div className="card p-6 space-y-4">
            <h2 className="text-base font-semibold text-gray-900">Document Details</h2>

            <div>
              <label className="label">Title *</label>
              <input {...register("title", { required: "Title is required" })} className="input-field" placeholder="e.g. Invoice from Acme Corp - Nov 2024" />
              {errors.title && <p className="text-red-500 text-xs mt-1">{errors.title.message}</p>}
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="label">Document Type *</label>
                <select {...register("document_type")} className="input-field">
                  {Object.entries(DOC_TYPE_LABELS).map(([k, v]) => (
                    <option key={k} value={k}>{v}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="label">Priority</label>
                <select {...register("priority")} className="input-field">
                  {["low", "medium", "high", "urgent"].map((p) => (
                    <option key={p} value={p}>{p.charAt(0).toUpperCase() + p.slice(1)}</option>
                  ))}
                </select>
              </div>
            </div>

            <div>
              <label className="label">Department</label>
              <input {...register("department")} className="input-field" placeholder="e.g. Finance, Legal, HR" />
            </div>

            <div>
              <label className="label">Description</label>
              <textarea {...register("description")} rows={3} className="input-field" placeholder="Brief description of the document..." />
            </div>

            <div>
              <label className="label">Tags (comma separated)</label>
              <input {...register("tags")} className="input-field" placeholder="e.g. urgent, q4, vendor" />
            </div>
          </div>

          <div className="flex gap-3">
            <button type="submit" className="btn-primary" disabled={isUploading}>
              {isUploading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Upload className="h-4 w-4" />}
              {isUploading ? "Uploading..." : "Upload Document"}
            </button>
            <button type="button" className="btn-secondary" onClick={() => router.back()}>
              Cancel
            </button>
          </div>
        </form>
      </div>
    </DashboardLayout>
  );
}
