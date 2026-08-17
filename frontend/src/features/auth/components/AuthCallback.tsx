import { useEffect, useRef } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { useAuthStore } from "../../../shared/stores/authStore";
import { LoadingSpinner } from "../../../shared/components/LoadingSpinner";

export function AuthCallback() {
  const [params] = useSearchParams();
  const { login } = useAuthStore();
  const navigate = useNavigate();
  const called = useRef(false);

  useEffect(() => {
    if (called.current) return;
    called.current = true;

    const access = params.get("access_token");
    const refresh = params.get("refresh_token");

    if (!access || !refresh) {
      navigate("/auth/error?reason=missing_tokens", { replace: true });
      return;
    }

    login(access, refresh);
    navigate("/dashboard", { replace: true });
  }, []);

  return (
    <div className="min-h-screen flex flex-col items-center justify-center gap-6" style={{ background: "var(--color-bg-base)" }}>
      <LoadingSpinner size={56} />
      <p className="font-mono text-neon text-sm animate-pulse-neon">Autenticando con GitHub...</p>
    </div>
  );
}
