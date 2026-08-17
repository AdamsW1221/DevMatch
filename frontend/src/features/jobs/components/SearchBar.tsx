import { Search, MapPin, Sparkles, X } from "lucide-react";
import { useState, type FormEvent } from "react";

type Props = {
  onSearch: (q: string, location: string) => void;
  loading: boolean;
};

const POPULAR_TAGS = [
  "Fullstack Python React",
  "Backend FastAPI",
  "Frontend TypeScript",
  "Go / Microservicios",
  "Remoto Global",
];

export function SearchBar({ onSearch, loading }: Props) {
  const [q, setQ] = useState("");
  const [location, setLocation] = useState("remote");

  const submit = (e: FormEvent) => {
    e.preventDefault();
    if (q.trim()) onSearch(q.trim(), location);
  };

  const handleTagClick = (tag: string) => {
    setQ(tag);
    onSearch(tag, location);
  };

  return (
    <div className="space-y-3">
      
      {/* ── Search Form ── */}
      <form onSubmit={submit} className="flex flex-col sm:flex-row items-stretch gap-3">
        
        {/* Keyword input */}
        <div className="relative flex-1">
          <Search size={18} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" />
          <input
            id="job-search-input"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Buscar por rol, tecnologías, ej: Python, React, FastAPI, Senior..."
            className="w-full pl-11 pr-10 py-3.5 rounded-2xl bg-slate-900/90 border border-white/10 text-white placeholder-slate-500 text-sm font-medium focus:outline-none focus:border-emerald-500/50 focus:ring-2 focus:ring-emerald-500/20 transition-all shadow-inner"
          />
          {q && (
            <button 
              type="button" 
              onClick={() => setQ("")} 
              className="absolute right-3.5 top-1/2 -translate-y-1/2 text-slate-500 hover:text-slate-300"
            >
              <X size={15} />
            </button>
          )}
        </div>

        {/* Location selector */}
        <div className="relative sm:w-56">
          <MapPin size={16} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500 pointer-events-none" />
          <select
            value={location}
            onChange={(e) => setLocation(e.target.value)}
            className="w-full pl-10 pr-8 py-3.5 rounded-2xl bg-slate-900/90 border border-white/10 text-slate-200 text-sm font-medium focus:outline-none focus:border-emerald-500/50 focus:ring-2 focus:ring-emerald-500/20 transition-all appearance-none cursor-pointer"
          >
            <option value="remote">Remoto (Global)</option>
            <option value="United States">Estados Unidos</option>
            <option value="Latin America">Latinoamérica</option>
            <option value="Europe">Europa</option>
            <option value="Spain">España</option>
            <option value="Mexico">México</option>
            <option value="Colombia">Colombia</option>
          </select>
        </div>

        {/* Search submit button */}
        <button
          type="submit"
          disabled={loading || !q.trim()}
          className="flex items-center justify-center gap-2 px-8 py-3.5 rounded-2xl bg-gradient-to-r from-emerald-400 to-teal-400 text-slate-950 font-bold text-sm shadow-lg shadow-emerald-500/20 hover:scale-[1.02] active:scale-[0.98] transition-all disabled:opacity-40 disabled:pointer-events-none"
        >
          <Search size={16} />
          <span>Buscar</span>
        </button>

      </form>

      {/* ── Suggested Tags ── */}
      <div className="flex items-center gap-2 flex-wrap pt-1">
        <span className="text-xs text-slate-500 font-medium flex items-center gap-1">
          <Sparkles size={12} className="text-emerald-400" />
          <span>Sugerencias:</span>
        </span>
        {POPULAR_TAGS.map((tag) => (
          <button
            key={tag}
            type="button"
            onClick={() => handleTagClick(tag)}
            className="px-2.5 py-1 rounded-lg text-xs font-medium bg-slate-900/70 border border-white/5 text-slate-400 hover:text-emerald-400 hover:border-emerald-500/30 transition-colors"
          >
            {tag}
          </button>
        ))}
      </div>

    </div>
  );
}
