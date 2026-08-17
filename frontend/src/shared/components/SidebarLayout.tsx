import { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import {
  LayoutDashboard,
  Briefcase,
  Cpu,
  LogOut,
  Menu,
  X,
  Terminal,
  Search,
  Bell,
  Sparkles,
  ExternalLink,
  Compass
} from "lucide-react";
import { useAuthStore } from "../stores/authStore";
import type { ReactNode } from "react";

type Props = { children: ReactNode };

export function SidebarLayout({ children }: Props) {
  const { state, logout } = useAuthStore();
  const { pathname } = useLocation();
  const [mobileOpen, setMobileOpen] = useState(false);

  const navItems = [
    { to: "/dashboard", label: "Dashboard General", icon: LayoutDashboard, badge: null },
    { to: "/dashboard/analyze", label: "Análisis Técnico", icon: Cpu, badge: "AI Core" },
    { to: "/jobs", label: "Bolsa de Empleos", icon: Briefcase, badge: "Matches" },
  ];

  return (
    <div className="min-h-screen bg-[#090D16] flex flex-col lg:flex-row text-slate-100">

      {/* ── Mobile Sidebar Overlay ── */}
      {mobileOpen && (
        <div
          className="fixed inset-0 bg-black/70 backdrop-blur-sm z-40 lg:hidden"
          onClick={() => setMobileOpen(false)}
        />
      )}

      {/* ═══════════════ SIDEBAR ═══════════════ */}
      <aside
        className={`fixed top-0 bottom-0 left-0 z-50 w-72 bg-[#0D121F] border-r border-white/5 flex flex-col justify-between transition-transform duration-300 ease-in-out lg:translate-x-0 ${mobileOpen ? "translate-x-0" : "-translate-x-full"
          }`}
      >
        {/* Top Branding */}
        <div>
          <div className="h-20 px-6 flex items-center justify-between border-b border-white/5">
            <Link to="/dashboard" className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-emerald-400 to-cyan-500 flex items-center justify-center shadow-lg shadow-emerald-500/20 text-slate-950">
                <Terminal size={20} strokeWidth={2.5} />
              </div>
              <div>
                <span className="text-lg font-bold tracking-tight text-white flex items-center gap-1.5">
                  Dev<span className="text-emerald-400">Match</span>
                </span>
              </div>
            </Link>

            <button
              onClick={() => setMobileOpen(false)}
              className="lg:hidden p-2 text-slate-400 hover:text-white"
            >
              <X size={20} />
            </button>
          </div>

          {/* Navigation Links */}
          <div className="p-4 space-y-6">

            <div>
              <span className="px-3 text-[11px] font-bold uppercase tracking-wider text-slate-500 font-mono">
                Plataforma
              </span>
              <nav className="mt-2 space-y-1.5">
                {navItems.map((item) => {
                  const isActive = pathname === item.to;
                  const Icon = item.icon;
                  return (
                    <Link
                      key={item.to}
                      to={item.to}
                      onClick={() => setMobileOpen(false)}
                      className={`flex items-center justify-between px-3.5 py-3 rounded-xl text-sm font-semibold transition-all duration-200 ${isActive
                          ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 shadow-sm"
                          : "text-slate-400 hover:text-white hover:bg-white/5"
                        }`}
                    >
                      <div className="flex items-center gap-3">
                        <Icon size={18} className={isActive ? "text-emerald-400" : "text-slate-400"} />
                        <span>{item.label}</span>
                      </div>
                      {item.badge && (
                        <span className={`text-[10px] uppercase font-bold px-2 py-0.5 rounded-full ${isActive
                            ? "bg-emerald-500/20 text-emerald-300"
                            : "bg-slate-800 text-slate-400 border border-white/5"
                          }`}>
                          {item.badge}
                        </span>
                      )}
                    </Link>
                  );
                })}
              </nav>
            </div>

            {/* Quick Links Section */}
            <div>
              <span className="px-3 text-[11px] font-bold uppercase tracking-wider text-slate-500 font-mono">
                Accesos Directos
              </span>
              <div className="mt-2 space-y-1">
                <a
                  href={`https://github.com/${state.user?.login || ""}`}
                  target="_blank"
                  rel="noreferrer"
                  className="flex items-center justify-between px-3.5 py-2.5 rounded-xl text-xs font-medium text-slate-400 hover:text-slate-200 hover:bg-white/5 transition-all"
                >
                  <div className="flex items-center gap-2.5">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor">
                      <path d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.531 1.032 1.531 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0 1 12 6.844a9.59 9.59 0 0 1 2.504.337c1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.02 10.02 0 0 0 22 12.017C22 6.484 17.522 2 12 2Z" />
                    </svg>
                    <span>Ver en GitHub</span>
                  </div>
                  <ExternalLink size={13} className="text-slate-500" />
                </a>

                <Link
                  to="/jobs"
                  className="flex items-center justify-between px-3.5 py-2.5 rounded-xl text-xs font-medium text-slate-400 hover:text-slate-200 hover:bg-white/5 transition-all"
                >
                  <div className="flex items-center gap-2.5">
                    <Compass size={15} />
                    <span>Explorar Ofertas Remotas</span>
                  </div>
                </Link>
              </div>
            </div>

          </div>
        </div>

        {/* User Card in Bottom Sidebar */}
        <div className="p-4 border-t border-white/5 bg-[#0A0E18]">
          <div className="flex items-center justify-between gap-3 p-3 rounded-2xl bg-white/5 border border-white/5">
            <div className="flex items-center gap-3 min-w-0">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-emerald-500/30 to-cyan-500/30 border border-emerald-500/40 flex items-center justify-center font-bold text-emerald-400 text-sm flex-shrink-0">
                {state.user?.login ? state.user.login.slice(0, 2).toUpperCase() : "DEV"}
              </div>
              <div className="min-w-0">
                <p className="text-sm font-bold text-white truncate">@{state.user?.login || "Usuario"}</p>
                <span className="text-[11px] text-emerald-400 font-medium flex items-center gap-1">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 inline-block" />
                  GitHub Conectado
                </span>
              </div>
            </div>

            <button
              onClick={logout}
              title="Cerrar Sesión"
              className="p-2 text-slate-400 hover:text-rose-400 hover:bg-rose-500/10 rounded-xl transition-all"
            >
              <LogOut size={16} />
            </button>
          </div>
        </div>

      </aside>

      {/* ═══════════════ MAIN CONTENT AREA ═══════════════ */}
      <div className="flex-1 lg:pl-72 flex flex-col min-w-0">

        {/* Topbar */}
        <header className="h-20 border-b border-white/5 bg-[#090D16]/90 backdrop-blur-xl px-6 sm:px-10 flex items-center justify-between sticky top-0 z-30">

          {/* Left Title / Search */}
          <div className="flex items-center gap-4 flex-1 max-w-xl">
            <button
              onClick={() => setMobileOpen(true)}
              className="lg:hidden p-2 text-slate-400 hover:text-white rounded-lg hover:bg-white/5"
            >
              <Menu size={22} />
            </button>

            <div className="hidden sm:flex items-center gap-3 w-full bg-slate-900/90 border border-white/10 rounded-xl px-4 py-2 text-sm text-slate-400 focus-within:border-emerald-500/50 transition-all">
              <Search size={16} className="text-slate-500" />
              <input
                type="text"
                placeholder="Buscar repositorios, tecnologías, empleos..."
                className="bg-transparent border-none outline-none text-slate-200 placeholder-slate-500 w-full text-xs"
              />
              <kbd className="text-[10px] font-mono bg-slate-800 text-slate-400 px-1.5 py-0.5 rounded border border-white/5">⌘K</kbd>
            </div>
          </div>

          {/* Right Actions */}
          <div className="flex items-center gap-4">
            <Link
              to="/dashboard/analyze"
              className="hidden sm:flex items-center gap-2 px-4 py-2 rounded-xl bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 text-xs font-bold hover:bg-emerald-500/20 transition-all"
            >
              <Sparkles size={14} />
              <span>Ejecutar Análisis IA</span>
            </Link>

            <div className="w-9 h-9 rounded-xl bg-slate-900 border border-white/10 flex items-center justify-center text-slate-400 hover:text-white transition-colors relative cursor-pointer">
              <Bell size={16} />
              <span className="absolute top-2 right-2 w-2 h-2 rounded-full bg-emerald-400" />
            </div>
          </div>

        </header>

        {/* Page Content Body */}
        <main className="flex-1 p-6 sm:p-10 max-w-[1600px] w-full mx-auto">
          {children}
        </main>

      </div>

    </div>
  );
}
