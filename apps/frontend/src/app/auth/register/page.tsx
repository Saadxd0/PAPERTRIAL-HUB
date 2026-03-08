"use client";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { apiClient } from "@/lib/api";
import { useAuth } from "@/hooks/useAuth";
import { FileText, Loader2 } from "lucide-react";
import Link from "next/link";
import toast from "react-hot-toast";

const schema = z
  .object({
    full_name: z.string().min(2, "Full name required"),
    email: z.string().email("Invalid email"),
    username: z.string().min(3, "Min 3 characters").max(30),
    department: z.string().optional(),
    password: z
      .string()
      .min(8, "Min 8 characters")
      .regex(/[A-Z]/, "Need one uppercase letter")
      .regex(/[0-9]/, "Need one number"),
    confirm_password: z.string(),
  })
  .refine((d) => d.password === d.confirm_password, {
    message: "Passwords do not match",
    path: ["confirm_password"],
  });

type RegisterForm = z.infer<typeof schema>;

export default function RegisterPage() {
  const { login } = useAuth();
  const [loading, setLoading] = useState(false);
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<RegisterForm>({ resolver: zodResolver(schema) });

  async function onSubmit(data: RegisterForm) {
    setLoading(true);
    try {
      await apiClient.post("/auth/register", {
        email: data.email,
        username: data.username,
        full_name: data.full_name,
        password: data.password,
        department: data.department || undefined,
      });
      toast.success("Account created! Signing you in...");
      await login(data.email, data.password);
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data
          ?.detail ?? "Registration failed";
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-brand-900 via-brand-700 to-brand-500 py-10">
      <div className="w-full max-w-md px-4">
        <div className="card p-8">
          {/* Logo */}
          <div className="flex items-center gap-3 mb-8">
            <div className="p-2 bg-brand-600 rounded-lg">
              <FileText className="h-6 w-6 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-900">DocuFlow</h1>
              <p className="text-xs text-gray-500">Document Processing Platform</p>
            </div>
          </div>

          <h2 className="text-2xl font-semibold text-gray-900 mb-1">Create account</h2>
          <p className="text-sm text-gray-500 mb-6">Join your organization's DocuFlow workspace</p>

          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <div>
              <label className="label">Full Name</label>
              <input {...register("full_name")} className="input-field" placeholder="John Smith" />
              {errors.full_name && <p className="text-red-500 text-xs mt-1">{errors.full_name.message}</p>}
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="label">Email</label>
                <input {...register("email")} type="email" className="input-field" placeholder="john@company.com" />
                {errors.email && <p className="text-red-500 text-xs mt-1">{errors.email.message}</p>}
              </div>
              <div>
                <label className="label">Username</label>
                <input {...register("username")} className="input-field" placeholder="jsmith" />
                {errors.username && <p className="text-red-500 text-xs mt-1">{errors.username.message}</p>}
              </div>
            </div>

            <div>
              <label className="label">Department <span className="text-gray-400">(optional)</span></label>
              <input {...register("department")} className="input-field" placeholder="Finance, Legal, HR..." />
            </div>

            <div>
              <label className="label">Password</label>
              <input {...register("password")} type="password" className="input-field" placeholder="Min 8 chars, 1 uppercase, 1 number" />
              {errors.password && <p className="text-red-500 text-xs mt-1">{errors.password.message}</p>}
            </div>

            <div>
              <label className="label">Confirm Password</label>
              <input {...register("confirm_password")} type="password" className="input-field" placeholder="••••••••" />
              {errors.confirm_password && <p className="text-red-500 text-xs mt-1">{errors.confirm_password.message}</p>}
            </div>

            <button type="submit" disabled={loading} className="btn-primary w-full justify-center">
              {loading && <Loader2 className="h-4 w-4 animate-spin" />}
              Create Account
            </button>
          </form>

          <p className="text-center text-sm text-gray-500 mt-6">
            Already have an account?{" "}
            <Link href="/auth/login" className="text-brand-600 hover:underline font-medium">
              Sign in
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
