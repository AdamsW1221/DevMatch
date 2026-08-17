import type { ActivityStats, LanguageStats } from "../types";
import { GitCommit, Flame, Calendar, Activity, Code2 } from "lucide-react";

type Props = { activity: ActivityStats; languages: LanguageStats };

const ACTIVITY_MAP: Record<string, { label: string; color: string; bg: string }> = {
  low:       { label: "Baja",      color: "#F43F5E", bg: "rgba(244, 63, 94, 0.1)" },
  medium:    { label: "Moderada",  color: "#F59E0B", bg: "rgba(245, 158, 11, 0.1)" },
  high:      { label: "Alta",      color: "#06B6D4", bg: "rgba(6, 182, 212, 0.1)" },
  very_high: { label: "Muy Alta",  color: "#10B981", bg: "rgba(16, 185, 129, 0.1)" },
};

const LANG_PALETTE = [
  "#10B981", "#06B6D4", "#6366F1", "#8B5CF6",
  "#F59E0B", "#EC4899", "#3B82F6", "#14B8A6",
];

export function ActivityChart({ activity, languages }: Props) {
  const topLangs = Object.entries(languages.distribution)
    .sort(([, a], [, b]) => b - a)
    .slice(0, 6);

  const actInfo = ACTIVITY_MAP[activity.level] || { label: "Normal", color: "#64748B", bg: "rgba(100, 116, 139, 0.1)" };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

      {/* ── Activity Overview Card ── */}
      <div className="premium-card rounded-3xl p-6 sm:p-7 space-y-6 flex flex-col justify-between">
        
        <div>
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2.5">
              <div className="w-9 h-9 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 flex items-center justify-center">
                <Activity size={18} />
              </div>
              <div>
                <h3 className="text-base font-bold text-white">Actividad en GitHub</h3>
                <p className="text-xs text-slate-400">Consistencia en el último año de desarrollo</p>
              </div>
            </div>

            <span 
              className="px-3 py-1 rounded-full text-xs font-bold border"
              style={{ color: actInfo.color, backgroundColor: actInfo.bg, borderColor: `${actInfo.color}30` }}
            >
              Frecuencia: {actInfo.label}
            </span>
          </div>

          <div className="grid grid-cols-2 gap-4 mt-6">
            
            <div className="p-4 rounded-2xl bg-slate-900/70 border border-white/5">
              <div className="flex items-center gap-2 text-slate-400 mb-2">
                <GitCommit size={15} className="text-emerald-400" />
                <span className="text-xs font-medium">Contribuciones (1 Año)</span>
              </div>
              <span className="text-2xl font-extrabold text-white font-mono">
                {activity.total_contributions_last_year.toLocaleString()}
              </span>
            </div>

            <div className="p-4 rounded-2xl bg-slate-900/70 border border-white/5">
              <div className="flex items-center gap-2 text-slate-400 mb-2">
                <Flame size={15} className="text-amber-400" />
                <span className="text-xs font-medium">Racha Más Larga</span>
              </div>
              <span className="text-2xl font-extrabold text-white font-mono">
                {activity.longest_streak_days} <span className="text-xs font-sans text-slate-400 font-normal">días</span>
              </span>
            </div>

            <div className="p-4 rounded-2xl bg-slate-900/70 border border-white/5">
              <div className="flex items-center gap-2 text-slate-400 mb-2">
                <Calendar size={15} className="text-cyan-400" />
                <span className="text-xs font-medium">Días Activos</span>
              </div>
              <span className="text-2xl font-extrabold text-white font-mono">
                {activity.active_days_last_year} <span className="text-xs font-sans text-slate-400 font-normal">días</span>
              </span>
            </div>

            <div className="p-4 rounded-2xl bg-slate-900/70 border border-white/5">
              <div className="flex items-center gap-2 text-slate-400 mb-2">
                <Activity size={15} className="text-indigo-400" />
                <span className="text-xs font-medium">Promedio Semanal</span>
              </div>
              <span className="text-2xl font-extrabold text-white font-mono">
                {activity.average_commits_per_week.toFixed(1)} <span className="text-xs font-sans text-slate-400 font-normal">commits</span>
              </span>
            </div>

          </div>
        </div>

      </div>

      {/* ── Languages Distribution Card ── */}
      <div className="premium-card rounded-3xl p-6 sm:p-7 space-y-6">
        
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-cyan-500/10 border border-cyan-500/20 text-cyan-400 flex items-center justify-center">
              <Code2 size={18} />
            </div>
            <div>
              <h3 className="text-base font-bold text-white">Distribución de Lenguajes</h3>
              <p className="text-xs text-slate-400">Porcentaje de código según análisis de bytes</p>
            </div>
          </div>

          <span className="text-xs font-mono px-3 py-1 rounded-full bg-slate-900 border border-white/10 text-slate-300">
            Principal: <strong className="text-emerald-400">{languages.primary}</strong>
          </span>
        </div>

        <div className="space-y-3.5 pt-2">
          {topLangs.map(([lang, pct], i) => {
            const color = LANG_PALETTE[i % LANG_PALETTE.length];
            return (
              <div key={lang} className="space-y-1.5">
                <div className="flex justify-between items-center text-xs">
                  <span className="font-semibold text-slate-200">{lang}</span>
                  <span className="font-mono font-bold" style={{ color }}>
                    {pct.toFixed(1)}%
                  </span>
                </div>

                <div className="w-full h-2 bg-slate-900 rounded-full overflow-hidden border border-white/5">
                  <div
                    className="h-full rounded-full transition-all duration-700"
                    style={{ width: `${pct}%`, backgroundColor: color, boxShadow: `0 0 6px ${color}60` }}
                  />
                </div>
              </div>
            );
          })}
        </div>

      </div>

    </div>
  );
}
