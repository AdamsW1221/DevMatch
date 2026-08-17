import { Link } from "react-router-dom";
import {
  Sparkles,
  ChevronRight,
  BookOpen,
  Users,
  GitFork,
  CheckCircle2,
  ArrowUpRight,
  Cpu,
  Briefcase,
  Flame,
  ShieldCheck
} from "lucide-react";
import { SidebarLayout } from "../../../shared/components/SidebarLayout";
import { LoadingSpinner } from "../../../shared/components/LoadingSpinner";
import { ErrorDisplay } from "../../../shared/components/ErrorDisplay";
import { useProfile } from "../hooks/useProfile";
import { useAuthStore } from "../../../shared/stores/authStore";

export function DashboardPage() {
  const { data: user, loading, error, refetch } = useProfile();
  const { state } = useAuthStore();

  const hour = new Date().getHours();
  const greeting = hour < 12 ? "Buenos días" : hour < 18 ? "Buenas tardes" : "Buenas noches";
  const displayName = user?.name || state.user?.login || "Desarrollador";

  return (
    <SidebarLayout>
      <div className="space-y-8 animate-fadeInUp">

        {/* ═══════════════ HEADER ═══════════════ */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-2 border-b border-white/5">
          <div>
            <h1 className="text-3xl font-extrabold text-white tracking-tight">
              {greeting}, <span className="text-emerald-400">{displayName}</span>
            </h1>
            <p className="text-slate-400 text-sm mt-1">
              Aquí tienes el resumen de tu perfil de GitHub y el estado de tu análisis de empleabilidad.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <Link
              to="/dashboard/analyze"
              id="dashboard-run-scan-btn"
              className="flex items-center gap-2.5 px-6 py-3 rounded-2xl bg-gradient-to-r from-emerald-400 to-teal-400 text-slate-950 font-bold text-sm shadow-lg shadow-emerald-500/20 hover:shadow-emerald-500/30 hover:scale-[1.02] active:scale-[0.98] transition-all"
            >
              <Sparkles size={16} />
              <span>Ejecutar Análisis Completo</span>
            </Link>
          </div>
        </div>

        {/* ═══════════════ LOADING & ERROR ═══════════════ */}
        {loading && (
          <div className="flex flex-col items-center justify-center py-28 gap-4">
            <LoadingSpinner size={48} />
            <p className="text-sm font-medium text-slate-400">Cargando información del perfil de GitHub...</p>
          </div>
        )}

        {error && <ErrorDisplay message={error} onRetry={refetch} />}

        {/* ═══════════════ MAIN CONTENT ═══════════════ */}
        {user && !loading && (
          <>
            {/* ── 4 Top KPI Cards (Estilo Enrolliq) ── */}
            <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">

              <KpiCard
                title="Repositorios Públicos"
                value={user.public_repos.toString()}
                change="Listos para escanear"
                isPositive={true}
                color="#10B981"
                icon={BookOpen}
              />

              <KpiCard
                title="Seguidores en GitHub"
                value={user.followers.toString()}
                change="Comunidad activa"
                isPositive={true}
                color="#06B6D4"
                icon={Users}
              />

              <KpiCard
                title="Siguiendo Developers"
                value={user.following.toString()}
                change="Networking técnico"
                isPositive={true}
                color="#8B5CF6"
                icon={GitFork}
              />

              <KpiCard
                title="Estado de Verificación"
                value="Activo"
                change="OAuth 2.0 Sincronizado"
                isPositive={true}
                color="#F59E0B"
                icon={ShieldCheck}
              />

            </div>

            {/* ── Main 2-Column Section (Enrolliq Layout) ── */}
            <div className="grid grid-cols-1 xl:grid-cols-3 gap-8 items-start">

              {/* Left Column (2/3 Width): Actionable Items & Architecture Status */}
              <div className="xl:col-span-2 space-y-6">

                {/* Module: Needing Action / Recommendations */}
                <div className="premium-card rounded-3xl p-6 sm:p-8 space-y-6">

                  <div className="flex items-center justify-between">
                    <div>
                      <h2 className="text-lg font-bold text-white flex items-center gap-2">
                        <span>Diagnóstico & Recomendaciones IA</span>
                        <span className="px-2.5 py-0.5 text-[11px] font-bold rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                          2 Acciones Sugeridas
                        </span>
                      </h2>
                      <p className="text-xs text-slate-400 mt-1">Heurísticas generadas a partir de tus últimos commits y ramas de código</p>
                    </div>

                    <Link
                      to="/dashboard/analyze"
                      className="text-xs font-semibold text-emerald-400 hover:text-emerald-300 flex items-center gap-1"
                    >
                      <span>Ver detalles</span>
                      <ChevronRight size={14} />
                    </Link>
                  </div>

                  {/* Cards inside Diagnóstico */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">

                    {/* Action 1 */}
                    <div className="p-5 rounded-2xl bg-slate-900/70 border border-emerald-500/20 hover:border-emerald-500/40 transition-all flex flex-col justify-between">
                      <div>
                        <div className="flex items-center justify-between mb-3">
                          <span className="px-2.5 py-1 rounded-md text-[11px] font-bold uppercase tracking-wider bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                            Alta Compatibilidad
                          </span>
                          <span className="text-xs text-slate-500">Reciente</span>
                        </div>
                        <h3 className="text-base font-bold text-white mb-1.5">Arquitectura Limpia & Modular</h3>
                        <p className="text-xs text-slate-400 leading-relaxed mb-4">
                          Tus proyectos muestran separación en capas y buenas prácticas. Esto incrementa tu calificación para puestos Mid/Senior.
                        </p>
                      </div>

                      <Link
                        to="/dashboard/analyze"
                        className="inline-flex items-center justify-between text-xs font-bold text-emerald-400 hover:text-emerald-300 pt-2 border-t border-white/5"
                      >
                        <span>Ver desglose de arquitectura</span>
                        <ArrowUpRight size={14} />
                      </Link>
                    </div>

                    {/* Action 2 */}
                    <div className="p-5 rounded-2xl bg-slate-900/70 border border-indigo-500/20 hover:border-indigo-500/40 transition-all flex flex-col justify-between">
                      <div>
                        <div className="flex items-center justify-between mb-3">
                          <span className="px-2.5 py-1 rounded-md text-[11px] font-bold uppercase tracking-wider bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
                            Oportunidad de Empleo
                          </span>
                          <span className="text-xs text-slate-500">Actualizado</span>
                        </div>
                        <h3 className="text-base font-bold text-white mb-1.5">Vacantes Remotas Disponibles</h3>
                        <p className="text-xs text-slate-400 leading-relaxed mb-4">
                          Encontramos ofertas de trabajo activas que buscan desarrolladores con tu stack exacto (Python, React, TypeScript).
                        </p>
                      </div>

                      <Link
                        to="/jobs"
                        className="inline-flex items-center justify-between text-xs font-bold text-indigo-400 hover:text-indigo-300 pt-2 border-t border-white/5"
                      >
                        <span>Ver empleos compatibles</span>
                        <ArrowUpRight size={14} />
                      </Link>
                    </div>

                  </div>

                </div>

                {/* Module: Quick Actions & Overview */}
                <div className="premium-card rounded-3xl p-6 sm:p-8 space-y-5">
                  <h2 className="text-lg font-bold text-white">Rutas de Trabajo</h2>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">

                    <Link
                      to="/dashboard/analyze"
                      className="group p-5 rounded-2xl bg-slate-900/50 hover:bg-slate-900 border border-white/5 hover:border-emerald-500/30 transition-all flex items-start gap-4"
                    >
                      <div className="w-12 h-12 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 flex items-center justify-center flex-shrink-0 group-hover:scale-105 transition-transform">
                        <Cpu size={22} />
                      </div>
                      <div>
                        <h3 className="text-sm font-bold text-white group-hover:text-emerald-400 transition-colors">
                          Score Técnico Ponderado
                        </h3>
                        <p className="text-xs text-slate-400 mt-1 leading-relaxed">
                          Evalúa lenguajes, frameworks, clean code y constancia en 6 dimensiones.
                        </p>
                      </div>
                    </Link>

                    <Link
                      to="/jobs"
                      className="group p-5 rounded-2xl bg-slate-900/50 hover:bg-slate-900 border border-white/5 hover:border-indigo-500/30 transition-all flex items-start gap-4"
                    >
                      <div className="w-12 h-12 rounded-xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center flex-shrink-0 group-hover:scale-105 transition-transform">
                        <Briefcase size={22} />
                      </div>
                      <div>
                        <h3 className="text-sm font-bold text-white group-hover:text-indigo-400 transition-colors">
                          Job Matching Inteligente
                        </h3>
                        <p className="text-xs text-slate-400 mt-1 leading-relaxed">
                          Descubre vacantes ordenadas con porcentaje de compatibilidad con tu código.
                        </p>
                      </div>
                    </Link>

                  </div>
                </div>

              </div>

              {/* Right Column (1/3 Width): Profile Summary & Status Card */}
              <div className="space-y-6">

                {/* Profile Card */}
                <div className="premium-card rounded-3xl p-6 sm:p-7 space-y-6 text-center">

                  <div className="relative inline-block mx-auto">
                    <img
                      src={user.avatar_url}
                      alt={user.login}
                      className="w-24 h-24 rounded-3xl border-2 border-emerald-400/40 p-1 bg-slate-900 object-cover shadow-xl shadow-emerald-500/10"
                    />
                    <div className="absolute -bottom-1 -right-1 w-6 h-6 rounded-full bg-emerald-400 border-2 border-[#090D16] flex items-center justify-center shadow-md">
                      <CheckCircle2 size={13} className="text-slate-950 stroke-[3]" />
                    </div>
                  </div>

                  <div>
                    <h2 className="text-xl font-extrabold text-white">{user.name || user.login}</h2>
                    <p className="text-xs font-mono text-emerald-400 mt-0.5">@{user.login}</p>
                    {user.bio && (
                      <p className="text-xs text-slate-400 mt-3 leading-relaxed px-2">
                        {user.bio}
                      </p>
                    )}
                  </div>

                  <div className="grid grid-cols-2 gap-3 pt-4 border-t border-white/5 text-center">
                    <div className="p-3 rounded-xl bg-slate-900/60 border border-white/5">
                      <span className="text-lg font-bold text-white font-mono block">{user.public_repos}</span>
                      <span className="text-[11px] text-slate-500">Repositorios</span>
                    </div>
                    <div className="p-3 rounded-xl bg-slate-900/60 border border-white/5">
                      <span className="text-lg font-bold text-white font-mono block">{user.followers}</span>
                      <span className="text-[11px] text-slate-500">Seguidores</span>
                    </div>
                  </div>

                  <a
                    href={`https://github.com/${user.login}`}
                    target="_blank"
                    rel="noreferrer"
                    className="w-full flex items-center justify-center gap-2 py-3 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-white/10 transition-colors"
                  >
                    <span>Ver perfil público en GitHub</span>
                    <ArrowUpRight size={14} />
                  </a>

                </div>

                {/* Score Booster Banner */}
                <div className="rounded-3xl p-6 bg-gradient-to-br from-emerald-500/10 via-teal-500/10 to-indigo-500/10 border border-emerald-500/20 space-y-4">
                  <div className="flex items-center gap-3">
                    <div className="w-9 h-9 rounded-xl bg-emerald-400 text-slate-950 flex items-center justify-center font-bold">
                      <Flame size={18} />
                    </div>
                    <div>
                      <h3 className="text-sm font-bold text-white">Score de Empleabilidad</h3>
                      <p className="text-[11px] text-emerald-400 font-medium">Algoritmo DevMatch</p>
                    </div>
                  </div>

                  <p className="text-xs text-slate-300 leading-relaxed">
                    Tu puntaje técnico pondera buenas prácticas, commits, arquitecturas y pruebas automatizadas.
                  </p>

                  <Link
                    to="/dashboard/analyze"
                    className="block w-full text-center py-2.5 rounded-xl bg-emerald-400 hover:bg-emerald-300 text-slate-950 font-bold text-xs shadow-md transition-all"
                  >
                    Ver mi puntuación técnica
                  </Link>
                </div>

              </div>

            </div>
          </>
        )}

      </div>
    </SidebarLayout>
  );
}

/* ── KPI Card Component (Enrolliq Style) ── */
function KpiCard({
  title,
  value,
  change,
  isPositive,
  color,
  icon: Icon
}: {
  title: string;
  value: string;
  change: string;
  isPositive: boolean;
  color: string;
  icon: typeof BookOpen;
}) {
  return (
    <div className="premium-card rounded-2xl p-6 flex flex-col justify-between hover:border-white/20 transition-all">
      <div className="flex items-center justify-between mb-4">
        <span className="text-xs font-semibold text-slate-400">{title}</span>
        <div
          className="w-10 h-10 rounded-xl flex items-center justify-center border"
          style={{ backgroundColor: `${color}15`, borderColor: `${color}30`, color }}
        >
          <Icon size={18} />
        </div>
      </div>

      <div>
        <div className="text-3xl font-extrabold text-white tracking-tight font-mono mb-2">
          {value}
        </div>
        <div className="flex items-center gap-1.5 text-xs">
          <span className={`font-semibold ${isPositive ? "text-emerald-400" : "text-rose-400"}`}>
            {change}
          </span>
        </div>
      </div>
    </div>
  );
}
