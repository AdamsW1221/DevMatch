const API_BASE = "http://localhost:8000/api/v1";

export const authApi = {
  loginUrl: () => `${API_BASE}/auth/login`,

  refresh: async (refreshToken: string) => {
    const res = await fetch(`${API_BASE}/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refreshToken }),
    });
    if (!res.ok) throw new Error("Token refresh failed");
    return res.json() as Promise<{ access_token: string }>;
  },
};
