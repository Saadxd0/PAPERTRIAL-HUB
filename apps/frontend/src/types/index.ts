export type UserRole = "admin" | "approver" | "reviewer" | "employee";

export interface User {
  id: number;
  email: string;
  username: string;
  full_name: string;
  role: UserRole;
  department: string | null;
  is_active: boolean;
  created_at: string;
  last_login: string | null;
}

export type DocumentType = "invoice" | "contract" | "form" | "purchase_request" | "compliance" | "other";
export type DocumentStatus = "draft" | "submitted" | "under_review" | "approved" | "rejected" | "archived";
export type Priority = "low" | "medium" | "high" | "urgent";

export interface DocumentListItem {
  id: number;
  title: string;
  document_type: DocumentType;
  status: DocumentStatus;
  priority: Priority;
  department: string | null;
  file_name: string;
  file_size: number;
  owner: UserPublic;
  created_at: string;
  updated_at: string;
}

export interface Document extends DocumentListItem {
  description: string | null;
  tags: string[];
  file_type: string;
  extracted_metadata: Record<string, unknown>;
  metadata_extracted: boolean;
  assigned_reviewer: UserPublic | null;
  assigned_approver: UserPublic | null;
  submitted_at: string | null;
  reviewed_at: string | null;
  approved_at: string | null;
}

export interface UserPublic {
  id: number;
  username: string;
  full_name: string;
  role: UserRole;
  department: string | null;
}

export interface PaginatedDocuments {
  items: DocumentListItem[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface Comment {
  id: number;
  document_id: number;
  comment_type: "comment" | "review_note" | "approval_note" | "rejection_reason" | "system";
  content: string;
  is_internal: boolean;
  author: UserPublic;
  created_at: string;
  updated_at: string;
}

export interface WorkflowTransition {
  id: number;
  document_id: number;
  from_status: DocumentStatus;
  to_status: DocumentStatus;
  comment: string | null;
  performed_by: UserPublic;
  created_at: string;
}

export interface Notification {
  id: number;
  document_id: number | null;
  notification_type: string;
  title: string;
  message: string;
  is_read: boolean;
  created_at: string;
  read_at: string | null;
}

export interface DashboardStats {
  total: number;
  by_status: Record<DocumentStatus, number>;
}

export interface AuditLog {
  id: number;
  action: string;
  user: UserPublic | null;
  document_id: number | null;
  description: string;
  metadata: Record<string, unknown>;
  ip_address: string | null;
  created_at: string;
}
