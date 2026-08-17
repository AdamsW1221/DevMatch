/**
 * apiClient — Fetch wrapper con auto-refresh de JWT y manejo de errores centralizado.
 * Mantiene el access token en memoria (never in localStorage).
 */
import { jwtDecode } from "jwt-decode";

const API_BASE = "http://localhost:8000/api/v1";

let _accessToken: string | null = null;

export const tokenStore = {
  get: () => _accessToken,
  set: (t: string) => { _accessToken = t; },
  clear: () => { _accessToken = null; sessionStorage.removeItem("dm_rt"); },
  getRefresh: () => sessionStorage.getItem("dm_rt"),
  setRefresh: (t: string) => sessionStorage.setItem("dm_rt", t),
};

async function refreshAccessToken(): Promise<string | null> {
  const rt = tokenStore.getRefresh();
  if (!rt) return null;
  try {
    const res = await fetch(`${API_BASE}/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: rt }),
    });
    if (!res.ok) { tokenStore.clear(); return null; }
    const { access_token } = await res.json();
    tokenStore.set(access_token);
    return access_token;
  } catch {
    tokenStore.clear();
    return null;
  }
}

function isTokenExpiredSoon(token: string): boolean {
  try {
    const { exp } = jwtDecode<{ exp: number }>(token);
    return Date.now() / 1000 > exp - 60;
  } catch { return true; }
}

export async function apiRequest<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  let token = tokenStore.get();
  if (token && isTokenExpiredSoon(token)) {
    token = await refreshAccessToken();
  }
  if (!token) throw new Error("Unauthenticated");

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
      ...options.headers,
    },
  });

  if (response.status === 401) {
    token = await refreshAccessToken();
    if (!token) throw new Error("Session expired");
    return apiRequest<T>(path, options);
  }

  const json = await response.json();
  if (!response.ok) throw new Error(json.error ?? "Request failed");
  return json as T;
}

export async function publicRequest<T>(path: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: { "Content-Type": "application/json", ...options.headers },
  });
  const json = await res.json();
  if (!res.ok) throw new Error(json.error ?? "Request failed");
  return json as T;
}
