import { useEffect, useRef } from "react";
import { Navigate, useSearchParams } from "react-router-dom";
import { useAuthStore } from "../stores/authStore";
import { LoadingSpinner } from "./LoadingSpinner";
import type { ReactNode } from "react";

/**
 * ProtectedRoute handles two scenarios:
 * 1. OAuth callback — if access_token + refresh_token are in URL params, store them first.
 * 2. Normal guard — redirect to "/" if not authenticated.
 */
export function ProtectedRoute({ children }: { children: ReactNode }) {
  const { state, login } = useAuthStore();
  const [params, setParams] = useSearchParams();
  const processed = useRef(false);

  const access = params.get("access_token");
  const refresh = params.get("refresh_token");

  useEffect(() => {
    if (processed.current || !access || !refresh) return;
    processed.current = true;
    login(access, refresh);
    // Clean tokens from URL
    setParams({}, { replace: true });
  }, [access, refresh, login, setParams]);

  // Still processing OAuth callback
  if (access && refresh && !processed.current) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center gap-4" style={{ background: "var(--color-bg-base)" }}>
        <LoadingSpinner size={48} />
        <p className="font-mono text-neon text-sm animate-pulse-neon">Autenticando...</p>
      </div>
    );
  }

  if (!state.isAuthenticated) return <Navigate to="/" replace />;
  return <>{children}</>;
}
