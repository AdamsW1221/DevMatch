import { AlertTriangle } from "lucide-react";

type Props = { message?: string; onRetry?: () => void };

export function ErrorDisplay({ message = "Algo salió mal.", onRetry }: Props) {
  return (
    <div className="flex flex-col items-center gap-4 py-16 text-center">
      <div className="p-4 rounded-full bg-rose-500/10 border border-rose-500/20">
        <AlertTriangle className="text-rose-400" size={28} />
      </div>
      <p className="text-slate-400 max-w-xs">{message}</p>
      {onRetry && (
        <button
          onClick={onRetry}
          className="px-5 py-2 rounded-lg border border-neon/30 text-neon text-sm hover:bg-neon/10 transition-colors"
        >
          Intentar de nuevo
        </button>
      )}
    </div>
  );
}
