import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { 
  Briefcase, 
  ArrowLeft, 
  RefreshCw, 
  ExternalLink,
  Cpu,
  FolderGit2
} from "lucide-react";
import { SidebarLayout } from "../../../shared/components/SidebarLayout";
import { LoadingSpinner } from "../../../shared/components/LoadingSpinner";
import { ErrorDisplay } from "../../../shared/components/ErrorDisplay";
import { ScoreDashboard } from "../components/ScoreDashboard";
import { TechStack } from "../components/TechStack";
import { ActivityChart } from "../components/ActivityChart";
import { profileApi } from "../services/profileApi";
import type { ProfileAnalysis, ProfileScore } from "../types";
import type { AsyncState } from "../../../shared/types";

type CombinedState = AsyncState<{ analysis: ProfileAnalysis; score: ProfileScore }>;

async function fetchAll(): Promise<{ analysis: ProfileAnalysis; score: ProfileScore }> {
  const [analysis, score] = await Promise.all([
    profileApi.analyze(),
    profileApi.getScore(),
  ]);
  return { analysis, score };
}

export function AnalyzePage() {
  const [state, setState] = useState<CombinedState>({ data: null, loading: true, error: null });

  const run = async () => {
    setState({ data: null, loading: true, error: null });
    try {
      const data = await fetchAll();
      setState({ data, loading: false, error: null });
    } catch (e) {
      setState({ data: null, loading: false, error: (e as Error).message });
    }
  };

  useEffect(() => { run(); }, []);

  return (
    <SidebarLayout>
      <div className="space-y-8 animate-fadeInUp pb-12">
        
        {/* ═══════════════ HEADER ═══════════════ */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-2 border-b border-white/5">
          <div className="flex items-center gap-4">
            <Link
              to="/dashboard"
              className="p-2.5 rounded-xl bg-slate-900 border border-white/10 text-slate-400 hover:text-white hover:border-white/20 transition-all flex-shrink-0"
              title="Volver al dashboard"
            >
              <ArrowLeft size={18} />
            </Link>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
                  Análisis de Perfil Técnico
                </h1>
                <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                  IA Ready
                </span>
              </div>
              <p className="text-slate-400 text-xs sm:text-sm mt-1">
                Score técnico, detección de arquitectura, amplitud de tecnologías y actividad.
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={run}
              disabled={state.loading}
              className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-slate-900 border border-white/10 text-slate-300 hover:text-white hover:border-white/20 text-xs font-semibold transition-all disabled:opacity-50"
            >
              <RefreshCw size={14} className={state.loading ? "animate-spin" : ""} />
              <span>Re-escanear</span>
            </button>

            <Link
              to="/jobs"
              className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-indigo-500 to-violet-600 text-white font-bold text-xs shadow-lg shadow-indigo-500/20 hover:scale-105 active:scale-95 transition-all"
            >
              <Briefcase size={15} />
              <span>Ver Empleos Compatibles</span>
            </Link>
          </div>
        </div>

        {/* ═══════════════ LOADING STATE ═══════════════ */}
        {state.loading && (
          <div className="premium-card rounded-3xl p-16 flex flex-col items-center justify-center text-center space-y-4 max-w-2xl mx-auto my-12">
            <div className="relative">
              <LoadingSpinner size={64} />
              <div className="absolute inset-0 flex items-center justify-center text-emerald-400">
                <Cpu size={24} />
              </div>
            </div>
            <div>
              <h3 className="text-lg font-bold text-white mb-1">Analizando tus Repositorios</h3>
              <p className="text-xs text-slate-400 max-w-sm mx-auto">
                Leyendo dependencias, calculando distribuciones de lenguajes y evaluando patrones de arquitectura...
              </p>
            </div>
            <span className="text-[11px] font-mono text-emerald-400 bg-emerald-500/10 px-3 py-1 rounded-full border border-emerald-500/20">
              Tiempo estimado: 5 a 15 segundos
            </span>
          </div>
        )}

        {state.error && !state.loading && <ErrorDisplay message={state.error} onRetry={run} />}

        {/* ═══════════════ RESULTS ═══════════════ */}
        {state.data && !state.loading && (
          <div className="space-y-8">
            
            {/* Score Component */}
            <ScoreDashboard score={state.data.score} />

            {/* Activity and Languages Chart */}
            <ActivityChart 
              activity={state.data.analysis.activity} 
              languages={state.data.analysis.languages} 
            />

            {/* Detected Tech Stack */}
            <TechStack tech={state.data.analysis.technologies} />

            {/* Repositories Scanned List */}
            <RepoList 
              repos={state.data.analysis.top_repos} 
              totalAnalyzed={state.data.analysis.total_repos_analyzed} 
            />

          </div>
        )}

      </div>
    </SidebarLayout>
  );
}

function RepoList({ repos, totalAnalyzed }: { repos: string[]; totalAnalyzed: number }) {
  if (!repos.length) return null;
  return (
    <div className="premium-card rounded-3xl p-6 sm:p-8 space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-xl bg-slate-800 border border-white/10 text-slate-300 flex items-center justify-center">
            <FolderGit2 size={16} />
          </div>
          <div>
            <h3 className="text-base font-bold text-white">Repositorios Clave Evaluados</h3>
            <p className="text-xs text-slate-400">Proyectos más representativos incluidos en el análisis</p>
          </div>
        </div>

        <span className="text-xs font-mono font-semibold px-3 py-1 rounded-full bg-slate-900 text-slate-300 border border-white/10">
          {totalAnalyzed} repositorios analizados
        </span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3 pt-2">
        {repos.map((repo) => (
          <a
            key={repo}
            href={`https://github.com/${repo}`}
            target="_blank"
            rel="noopener noreferrer"
            className="group flex items-center justify-between p-4 rounded-xl bg-slate-900/60 border border-white/5 hover:border-emerald-500/30 hover:bg-slate-900 transition-all"
          >
            <div className="flex items-center gap-2.5 min-w-0">
              <span className="w-2 h-2 rounded-full bg-emerald-400 flex-shrink-0" />
              <span className="text-xs font-mono font-semibold text-slate-200 group-hover:text-emerald-400 transition-colors truncate">
                {repo}
              </span>
            </div>
            <ExternalLink size={13} className="text-slate-500 group-hover:text-white transition-colors flex-shrink-0 ml-2" />
          </a>
        ))}
      </div>
    </div>
  );
}
