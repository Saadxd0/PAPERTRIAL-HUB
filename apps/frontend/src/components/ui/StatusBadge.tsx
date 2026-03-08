import { cn, STATUS_COLORS, STATUS_LABELS, PRIORITY_COLORS } from "@/lib/utils";

interface BadgeProps {
  value: string;
  type?: "status" | "priority" | "role";
  className?: string;
}

const ROLE_COLORS: Record<string, string> = {
  admin: "bg-purple-100 text-purple-700",
  approver: "bg-blue-100 text-blue-700",
  reviewer: "bg-teal-100 text-teal-700",
  employee: "bg-gray-100 text-gray-700",
};

export function Badge({ value, type = "status", className }: BadgeProps) {
  const colorMap = type === "status" ? STATUS_COLORS : type === "priority" ? PRIORITY_COLORS : ROLE_COLORS;
  const label = type === "status" ? STATUS_LABELS[value] ?? value : value;

  return (
    <span
      className={cn(
        "inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium capitalize",
        colorMap[value] ?? "bg-gray-100 text-gray-600",
        className
      )}
    >
      {label}
    </span>
  );
}
