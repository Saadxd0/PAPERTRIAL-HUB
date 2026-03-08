import Cookies from "js-cookie";
import { apiClient } from "./api";
import type { User } from "@/types";

interface LoginResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export async function login(email: string, password: string): Promise<User> {
  const { data } = await apiClient.post<LoginResponse>("/auth/login", { email, password });
  Cookies.set("access_token", data.access_token, { secure: true, sameSite: "strict", expires: 1 });
  Cookies.set("refresh_token", data.refresh_token, { secure: true, sameSite: "strict", expires: 7 });
  return getMe();
}

export async function logout(): Promise<void> {
  Cookies.remove("access_token");
  Cookies.remove("refresh_token");
}

export async function getMe(): Promise<User> {
  const { data } = await apiClient.get<User>("/auth/me");
  return data;
}

export function getToken(): string | undefined {
  return Cookies.get("access_token");
}

export function isAuthenticated(): boolean {
  return !!getToken();
}
