import { Link, useSearchParams } from "react-router-dom";
import { ShieldX } from "lucide-react";

const REASONS: Record<string, string> = {
  missing_tokens: "No se recibieron tokens de autenticación.",
  session_expired: "Tu sesión expiró. Por favor inicia sesión de nuevo.",
};

export function AuthError() {
  const [params] = useSearchParams();
  const reason = params.get("reason") ?? "unknown";
  const message = REASONS[reason] ?? "Error de autenticación desconocido.";

  return (
    <div className="min-h-screen flex flex-col items-center justify-center gap-6 px-6" style={{ background: "var(--color-bg-base)" }}>
      <div className="p-5 rounded-2xl bg-rose-500/10 border border-rose-500/20">
        <ShieldX size={36} className="text-rose-400" />
      </div>
      <h1 className="text-2xl font-bold text-white">Error de autenticación</h1>
      <p className="text-slate-400 text-center max-w-sm">{message}</p>
      <Link
        to="/"
        className="px-6 py-3 rounded-xl bg-neon/10 border border-neon/30 text-neon font-medium hover:bg-neon/20 transition-all"
      >
        Volver al inicio
      </Link>
    </div>
  );
}
