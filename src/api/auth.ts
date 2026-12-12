import { API_BASE, apiFetch } from "./chat";

export interface AuthResult {
  access_token: string;
  token_type: string;
  user_id: number;
  username: string;
}

export function login(username: string, password: string): Promise<AuthResult> {
  return apiFetch<AuthResult>(`${API_BASE}/auth/login`, {
    method: "POST",
    body: JSON.stringify({ username, password }),
  });
}

export function register(username: string, password: string): Promise<AuthResult> {
  return apiFetch<AuthResult>(`${API_BASE}/auth/register`, {
    method: "POST",
    body: JSON.stringify({
      username,
      password,
      email: username.includes("@") ? username : undefined,
    }),
  });
}
