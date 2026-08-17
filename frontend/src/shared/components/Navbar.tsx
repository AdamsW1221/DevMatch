import { Link, useLocation } from "react-router-dom";
import { LayoutDashboard, Briefcase, LogOut, Code2 } from "lucide-react";
import { useAuthStore } from "../stores/authStore";

const navLinks = [
  { to: "/dashboard", label: "Dashboard", Icon: LayoutDashboard },
  { to: "/jobs", label: "Empleos", Icon: Briefcase },
];

export function Navbar() {
  const { state, logout } = useAuthStore();
  const { pathname } = useLocation();

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 glass border-b border-white/5">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
        {/* Logo */}
        <Link to="/dashboard" className="flex items-center gap-2 group">
          <div className="w-8 h-8 rounded-lg bg-neon/10 border border-neon/30 flex items-center justify-center glow-neon group-hover:bg-neon/20 transition-all">
            <Code2 size={16} className="text-neon" />
          </div>
          <span className="font-mono font-bold text-white text-lg tracking-tight">
            Dev<span className="text-neon">Match</span>
          </span>
        </Link>

        {/* Links */}
        <div className="flex items-center gap-1">
          {navLinks.map(({ to, label, Icon }) => (
            <Link
              key={to}
              to={to}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                pathname === to
                  ? "bg-neon/10 text-neon border border-neon/20"
                  : "text-slate-400 hover:text-white hover:bg-white/5"
              }`}
            >
              <Icon size={15} />
              <span className="hidden sm:inline">{label}</span>
            </Link>
          ))}
        </div>

        {/* User */}
        <div className="flex items-center gap-3">
          {state.user && (
            <span className="hidden md:block font-mono text-xs text-slate-500">
              @{state.user.login}
            </span>
          )}
          <button
            onClick={logout}
            className="flex items-center gap-2 px-3 py-2 rounded-lg text-slate-400 hover:text-rose-400 hover:bg-rose-500/10 transition-all text-sm"
          >
            <LogOut size={15} />
            <span className="hidden sm:inline">Salir</span>
          </button>
        </div>
      </div>
    </nav>
  );
}
