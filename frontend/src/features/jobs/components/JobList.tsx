import type { Job } from "../types";
import { JobCard } from "./JobCard";
import { SearchX, ChevronLeft, ChevronRight } from "lucide-react";

type Props = {
  jobs: Job[];
  page?: number;
  totalPages?: number;
  total?: number;
  onPageChange?: (page: number) => void;
};

export function JobList({ jobs, page = 1, totalPages = 1, total, onPageChange }: Props) {
  if (!jobs.length) {
    return (
      <div className="premium-card rounded-3xl p-16 text-center space-y-4 max-w-xl mx-auto my-8">
        <div className="w-12 h-12 rounded-2xl bg-slate-900 border border-white/10 text-slate-500 flex items-center justify-center mx-auto">
          <SearchX size={24} />
        </div>
        <div>
          <h3 className="text-base font-bold text-white mb-1">No se encontraron resultados</h3>
          <p className="text-xs text-slate-400">
            Intenta cambiar los términos de búsqueda o selecciona otra región en el selector de ubicación.
          </p>
        </div>
      </div>
    );
  }

  // Generar números de página a mostrar
  const getPageNumbers = () => {
    const pages: (number | string)[] = [];
    const maxVisible = 5;

    if (totalPages <= maxVisible) {
      for (let i = 1; i <= totalPages; i++) pages.push(i);
    } else {
      pages.push(1);
      if (page > 3) pages.push("...");

      const start = Math.max(2, page - 1);
      const end = Math.min(totalPages - 1, page + 1);

      for (let i = start; i <= end; i++) {
        pages.push(i);
      }

      if (page < totalPages - 2) pages.push("...");
      pages.push(totalPages);
    }
    return pages;
  };

  return (
    <div className="space-y-8">
      {/* Job Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
        {jobs.map((job) => (
          <JobCard key={job.id} job={job} />
        ))}
      </div>

      {/* Pagination Bar */}
      {totalPages > 1 && onPageChange && (
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4 pt-6 border-t border-white/5">
          <div className="text-xs text-slate-400">
            Página <span className="font-bold text-white">{page}</span> de{" "}
            <span className="font-bold text-white">{totalPages}</span>
            {total != null && (
              <span>
                {" "}
                (Total: <span className="font-bold font-mono text-emerald-400">{total}</span> ofertas)
              </span>
            )}
          </div>

          <div className="flex items-center gap-1.5">
            {/* Prev Page Button */}
            <button
              onClick={() => onPageChange(page - 1)}
              disabled={page <= 1}
              className="flex items-center gap-1 px-3 py-2 rounded-xl bg-slate-900 border border-white/10 text-xs font-semibold text-slate-300 hover:text-white hover:bg-slate-800 disabled:opacity-30 disabled:cursor-not-allowed transition-all"
            >
              <ChevronLeft size={14} />
              <span>Anterior</span>
            </button>

            {/* Numeric Page Buttons */}
            <div className="flex items-center gap-1">
              {getPageNumbers().map((p, idx) =>
                typeof p === "number" ? (
                  <button
                    key={idx}
                    onClick={() => onPageChange(p)}
                    className={`w-9 h-9 rounded-xl text-xs font-bold font-mono transition-all ${
                      p === page
                        ? "bg-emerald-400 text-slate-950 shadow-md shadow-emerald-400/20"
                        : "bg-slate-900 border border-white/10 text-slate-400 hover:text-white hover:bg-slate-800"
                    }`}
                  >
                    {p}
                  </button>
                ) : (
                  <span key={idx} className="px-2 text-slate-600 font-mono text-xs">
                    {p}
                  </span>
                )
              )}
            </div>

            {/* Next Page Button */}
            <button
              onClick={() => onPageChange(page + 1)}
              disabled={page >= totalPages}
              className="flex items-center gap-1 px-3 py-2 rounded-xl bg-slate-900 border border-white/10 text-xs font-semibold text-slate-300 hover:text-white hover:bg-slate-800 disabled:opacity-30 disabled:cursor-not-allowed transition-all"
            >
              <span>Siguiente</span>
              <ChevronRight size={14} />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
