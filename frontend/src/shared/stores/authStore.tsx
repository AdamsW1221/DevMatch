import { createContext, useContext, useReducer, useCallback, type ReactNode } from "react";
import { tokenStore } from "../lib/apiClient";
import { jwtDecode } from "jwt-decode";

type User = { id: string; login: string; avatar_url?: string };
type State = { user: User | null; isAuthenticated: boolean };
type Action =
  | { type: "LOGIN"; payload: User }
  | { type: "LOGOUT" };

const reducer = (_state: State, action: Action): State => {
  switch (action.type) {
    case "LOGIN": return { user: action.payload, isAuthenticated: true };
    case "LOGOUT": return { user: null, isAuthenticated: false };
  }
};

const AuthContext = createContext<{
  state: State;
  login: (access: string, refresh: string) => void;
  logout: () => void;
} | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(reducer, { user: null, isAuthenticated: false });

  const login = useCallback((access: string, refresh: string) => {
    tokenStore.set(access);
    tokenStore.setRefresh(refresh);
    try {
      const payload = jwtDecode<{ sub: string; login: string }>(access);
      dispatch({ type: "LOGIN", payload: { id: payload.sub, login: payload.login } });
    } catch { tokenStore.clear(); }
  }, []);

  const logout = useCallback(() => {
    tokenStore.clear();
    dispatch({ type: "LOGOUT" });
  }, []);

  return <AuthContext.Provider value={{ state, login, logout }}>{children}</AuthContext.Provider>;
}

export const useAuthStore = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuthStore must be used within AuthProvider");
  return ctx;
};
