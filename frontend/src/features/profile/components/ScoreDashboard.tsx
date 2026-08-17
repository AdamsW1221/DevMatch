import type { ProfileScore, ScoreDimension } from "../types";
import { 
  BarChart3, 
  Activity, 
  CheckCircle2, 
  Layers, 
  Cpu, 
  Globe, 
  Award
} from "lucide-react";

type Props = { score: ProfileScore };

const SENIORITY_STYLES: Record<string, { badge: string; text: string }> = {
  "Junior Developer":    { badge: "bg-amber-500/10 text-amber-400 border-amber-500/30", text: "Junior" },
  "Mid-Level Developer": { badge: "bg-cyan-500/10 text-cyan-400 border-cyan-500/30", text: "Mid-Level" },
  "Senior Developer":    { badge: "bg-violet-500/10 text-violet-400 border-violet-500/30", text: "Senior" },
  "Lead / Arquitecto":   { badge: "bg-emerald-500/10 text-emerald-400 border-emerald-500/30", text: "Lead / Arquitecto" },
};

const DIM_ICONS = [BarChart3, Activity, CheckCircle2, Layers, Cpu, Globe];

export function ScoreDashboard({ score }: Props) {
  const dims: ScoreDimension[] = [
    score.languages, score.activity, score.code_quality,
    score.technology_breadth, score.architecture, score.code_language,
  ];

  const seniority = SENIORITY_STYLES[score.seniority_label] || {
    badge: "bg-slate-800 text-slate-300 border-white/10",
    text: score.seniority_label,
  };

  return (
    <div className="space-y-6">

      {/* ── Main Score Hero Card ── */}
      <div className="premium-card rounded-3xl p-6 sm:p-8 flex flex-col md:flex-row items-center gap-8">
        
        {/* SVG Circular Progress Score */}
        <div className="flex-shrink-0 relative">
          <ScoreRing value={score.overall} />
        </div>

        {/* Score Breakdown & Seniority Information */}
        <div className="flex-1 text-center md:text-left space-y-4">
          
          <div className="flex flex-wrap items-center justify-center md:justify-start gap-3">
            <span className="text-xs font-mono uppercase font-bold tracking-widest text-slate-400">
              Evaluación Técnica Global
            </span>
            <span className={`px-3 py-1 rounded-full text-xs font-bold border ${seniority.badge}`}>
              Nivel: {seniority.text}
            </span>
          </div>

          <div>
            <div className="flex items-baseline justify-center md:justify-start gap-2">
              <span className="text-5xl sm:text-6xl font-extrabold text-white font-mono tracking-tight">
                {score.overall.toFixed(1)}
              </span>
              <span className="text-xl font-bold text-slate-500 font-mono">/ 100</span>
            </div>
            <p className="text-xs sm:text-sm text-slate-400 mt-1">
              Puntuación ponderada calculada a partir de 6 dimensiones objetivas de tu perfil de GitHub.
            </p>
          </div>

          {/* Recommended Roles */}
          <div>
            <span className="text-xs font-semibold text-slate-300 block mb-2">
              Roles Compatibles Recomendados:
            </span>
            <div className="flex flex-wrap gap-2 justify-center md:justify-start">
              {score.recommended_roles.map((role) => (
                <span
                  key={role}
                  className="px-3 py-1 rounded-xl bg-slate-900/80 border border-white/10 text-xs font-semibold text-slate-200"
                >
                  {role}
                </span>
              ))}
            </div>
          </div>

          {/* Keywords */}
          {score.search_keywords.length > 0 && (
            <div className="pt-2">
              <div className="flex flex-wrap gap-1.5 justify-center md:justify-start">
                {score.search_keywords.map((kw) => (
                  <span
                    key={kw}
                    className="px-2.5 py-0.5 rounded-md bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-[11px] font-mono font-medium"
                  >
                    #{kw}
                  </span>
                ))}
              </div>
            </div>
          )}

        </div>

      </div>

      {/* ── 6 Dimension Cards Grid ── */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
        {dims.map((dim, index) => (
          <DimensionCard key={dim.label} dim={dim} icon={DIM_ICONS[index]} />
        ))}
      </div>

    </div>
  );
}

/* ── Circular Score Component ── */
function ScoreRing({ value }: { value: number }) {
  const size = 140;
  const strokeWidth = 10;
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (value / 100) * circumference;
  
  const color = value >= 75 ? "#10B981" : value >= 50 ? "#06B6D4" : value >= 35 ? "#F59E0B" : "#F43F5E";

  return (
    <div className="relative flex items-center justify-center">
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} className="rotate-[-90deg]">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="#1E293B"
          strokeWidth={strokeWidth}
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth={strokeWidth}
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          strokeLinecap="round"
          className="progress-ring-circle"
          style={{ filter: `drop-shadow(0 0 10px ${color}60)` }}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
        <Award size={18} style={{ color }} className="mb-0.5" />
        <span className="text-3xl font-extrabold text-white font-mono leading-none">
          {Math.round(value)}
        </span>
        <span className="text-[10px] uppercase font-bold tracking-widest text-slate-500 mt-0.5">
          Score
        </span>
      </div>
    </div>
  );
}

/* ── Dimension Card ── */
function DimensionCard({ dim, icon: Icon }: { dim: ScoreDimension; icon: typeof BarChart3 }) {
  const score = dim.score;
  const color = score >= 75 ? "#10B981" : score >= 50 ? "#06B6D4" : score >= 35 ? "#F59E0B" : "#F43F5E";

  return (
    <div className="premium-card rounded-2xl p-5 flex flex-col justify-between space-y-4">
      
      <div>
        {/* Header */}
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2.5">
            <div 
              className="w-9 h-9 rounded-xl flex items-center justify-center border"
              style={{ backgroundColor: `${color}15`, borderColor: `${color}30`, color }}
            >
              <Icon size={18} />
            </div>
            <div>
              <h3 className="text-sm font-bold text-white leading-snug">{dim.label}</h3>
              <span className="text-[11px] text-slate-500 font-medium">Peso: {Math.round(dim.weight * 100)}%</span>
            </div>
          </div>

          <div className="text-right">
            <span className="text-xl font-bold font-mono" style={{ color }}>
              {Math.round(score)}
            </span>
            <span className="text-xs text-slate-600 font-mono">/100</span>
          </div>
        </div>

        {/* Progress Bar */}
        <div className="w-full h-2 bg-slate-900 rounded-full overflow-hidden mb-4 border border-white/5">
          <div
            className="h-full rounded-full transition-all duration-1000"
            style={{ width: `${score}%`, backgroundColor: color, boxShadow: `0 0 8px ${color}60` }}
          />
        </div>

        {/* Breakdown Items */}
        <div className="space-y-2 pt-2 border-t border-white/5">
          {Object.entries(dim.breakdown).map(([k, v]) => (
            <div key={k} className="flex items-center justify-between text-xs gap-2">
              <span className="text-slate-400 capitalize truncate">{k.replace(/_/g, " ")}</span>
              <span className="font-mono text-slate-200 font-semibold truncate max-w-[60%] text-right">
                {v}
              </span>
            </div>
          ))}
        </div>
      </div>

    </div>
  );
}
