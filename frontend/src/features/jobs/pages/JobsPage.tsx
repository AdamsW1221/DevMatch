import { useEffect, useState } from "react";
import { Sparkles, Search, Briefcase, CheckCircle2, SlidersHorizontal } from "lucide-react";
import { SidebarLayout } from "../../../shared/components/SidebarLayout";
import { LoadingSpinner } from "../../../shared/components/LoadingSpinner";
import { ErrorDisplay } from "../../../shared/components/ErrorDisplay";
import { SearchBar } from "../components/SearchBar";
import { JobList } from "../components/JobList";
import { useJobs } from "../hooks/useJobs";

type Mode = "matches" | "search";

export function JobsPage() {
  const { data: jobs, pagination, loading, error, fetchMatches, search, goToPage } = useJobs();
  const [mode, setMode] = useState<Mode>("matches");

  useEffect(() => {
    fetchMatches();
  }, []);

  const handleSearch = (q: string, location: string) => {
    setMode("search");
    search(q, location);
  };

  const handleMatches = () => {
    setMode("matches");
    fetchMatches();
  };

  return (
    <SidebarLayout>
      <div className="space-y-8 animate-fadeInUp pb-12">
        {/* ═══════════════ HEADER ═══════════════ */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-2 border-b border-white/5">
          <div>
            <div className="flex items-center gap-2.5">
              <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
                Bolsa de Empleos & Matching
              </h1>
              <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                Multi-Fuente Live
              </span>
            </div>
            <p className="text-slate-400 text-xs sm:text-sm mt-1">
              Ofertas en tiempo real de LinkedIn, RemoteOK, Remotive, Arbeitnow, Jobicy, Himalayas, Hacker News y JobSpy.
            </p>
          </div>

          {/* Mode Switch Tabs */}
          <div className="flex items-center gap-1.5 p-1 rounded-2xl bg-slate-900 border border-white/10 w-fit">
            <button
              onClick={handleMatches}
              className={`flex items-center gap-2 px-5 py-2.5 rounded-xl text-xs font-bold transition-all ${mode === "matches"
                  ? "bg-emerald-400 text-slate-950 shadow-md shadow-emerald-400/20"
                  : "text-slate-400 hover:text-white"
                }`}
            >
              <Sparkles size={15} />
              <span>Mis Matches IA</span>
            </button>

            <button
              onClick={() => setMode("search")}
              className={`flex items-center gap-2 px-5 py-2.5 rounded-xl text-xs font-bold transition-all ${mode === "search"
                  ? "bg-emerald-400 text-slate-950 shadow-md shadow-emerald-400/20"
                  : "text-slate-400 hover:text-white"
                }`}
            >
              <Search size={15} />
              <span>Búsqueda Manual</span>
            </button>
          </div>
        </div>

        {/* ═══════════════ MATCHES / SEARCH BANNERS ═══════════════ */}
        {mode === "matches" ? (
          <div className="p-5 rounded-2xl bg-gradient-to-r from-emerald-500/10 via-teal-500/5 to-slate-900 border border-emerald-500/20 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-emerald-500/20 border border-emerald-500/30 text-emerald-400 flex items-center justify-center flex-shrink-0">
                <Sparkles size={20} />
              </div>
              <div>
                <h3 className="text-sm font-bold text-white flex items-center gap-2">
                  <span>Filtro Inteligente Sincronizado con tus Estadísticas GitHub</span>
                  <CheckCircle2 size={14} className="text-emerald-400" />
                </h3>
                <p className="text-xs text-slate-400 mt-0.5">
                  Filtrando estrictamente según tu nivel de seniority y tecnologías analizadas en tu perfil.
                </p>
              </div>
            </div>

            <button
              onClick={() => setMode("search")}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-slate-200 border border-white/10 text-xs font-semibold transition-all flex-shrink-0"
            >
              <SlidersHorizontal size={13} />
              <span>Ver todas las ofertas sin filtro de perfil</span>
            </button>
          </div>
        ) : (
          <div className="premium-card rounded-3xl p-6">
            <SearchBar onSearch={handleSearch} loading={loading} />
          </div>
        )}

        {/* ═══════════════ STATUS / RESULTS COUNT ═══════════════ */}
        {jobs && !loading && (
          <div className="flex items-center justify-between px-1 text-xs text-slate-400 font-medium">
            <span>
              Mostrando página <strong className="text-white font-mono">{pagination.page}</strong> de{" "}
              <strong className="text-white font-mono">{pagination.totalPages}</strong> (
              <strong className="text-emerald-400 font-mono">{pagination.total}</strong> ofertas encontradas)
            </span>
            <span className="text-slate-500">
              {mode === "matches" ? "Sincronizado con tus estadísticas de perfil" : "Búsqueda global multi-fuente"}
            </span>
          </div>
        )}

        {/* ═══════════════ LOADING STATE ═══════════════ */}
        {loading && (
          <div className="premium-card rounded-3xl p-16 flex flex-col items-center justify-center text-center space-y-4 max-w-xl mx-auto my-12">
            <div className="relative">
              <LoadingSpinner size={64} />
              <div className="absolute inset-0 flex items-center justify-center text-emerald-400">
                <Briefcase size={22} />
              </div>
            </div>
            <div>
              <h3 className="text-lg font-bold text-white mb-1">
                {mode === "matches" ? "Filtrando ofertas compatibles con tu stack..." : "Buscando en múltiples bolsas de empleo..."}
              </h3>
              <p className="text-xs text-slate-400 max-w-sm mx-auto">
                {mode === "matches"
                  ? "Consultando RemoteOK, Remotive, Arbeitnow, Jobicy, Himalayas, Hacker News, JobSpy y RapidAPI..."
                  : "Extrayendo vacantes en vivo..."}
              </p>
            </div>
            <span className="text-[11px] font-mono text-emerald-400 bg-emerald-500/10 px-3 py-1 rounded-full border border-emerald-500/20">
              {mode === "matches" ? "Matching Inteligente Activo" : "Búsqueda Concurrente"}
            </span>
          </div>
        )}

        {/* Error State */}
        {error && !loading && <ErrorDisplay message={error} onRetry={handleMatches} />}

        {/* Jobs List Grid with Pagination */}
        {jobs && !loading && (
          <JobList
            jobs={jobs}
            page={pagination.page}
            totalPages={pagination.totalPages}
            total={pagination.total}
            onPageChange={goToPage}
          />
        )}
      </div>
    </SidebarLayout>
  );
}
