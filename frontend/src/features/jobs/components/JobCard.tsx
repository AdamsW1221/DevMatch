import { ExternalLink, MapPin, Building2, Clock, DollarSign, Wifi, CheckCircle2, Globe } from "lucide-react";
import type { Job } from "../types";

type Props = { job: Job };

export function JobCard({ job }: Props) {
  const salary =
    job.salary_min && job.salary_max
      ? `${job.salary_currency ?? "$"}${(job.salary_min / 1000).toFixed(0)}k - ${(job.salary_max / 1000).toFixed(0)}k`
      : job.salary_min
      ? `${job.salary_currency ?? "$"}${(job.salary_min / 1000).toFixed(0)}k+`
      : null;

  const matchPct =
    job.match_score != null
      ? job.match_score > 1
        ? Math.round(job.match_score)
        : Math.round(job.match_score * 100)
      : null;

  const isHighMatch = matchPct != null && matchPct >= 75;

  return (
    <article className="premium-card rounded-3xl p-6 flex flex-col justify-between space-y-5 hover:border-emerald-500/30 transition-all group">
      <div>
        {/* Top Header with Title & Match Badge */}
        <div className="flex items-start justify-between gap-4 mb-3">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-1">
              {job.source && (
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold uppercase tracking-wider bg-slate-800 text-slate-300 border border-white/5">
                  <Globe size={10} className="text-emerald-400" />
                  <span>{job.source}</span>
                </span>
              )}
            </div>

            <h3 className="text-base sm:text-lg font-bold text-white group-hover:text-emerald-400 transition-colors line-clamp-2 leading-snug">
              {job.title}
            </h3>

            <div className="flex items-center gap-2 mt-1.5 text-xs text-slate-400">
              <Building2 size={14} className="text-slate-500 flex-shrink-0" />
              <span className="font-semibold text-slate-300 truncate">{job.company}</span>
            </div>
          </div>

          {matchPct != null && (
            <div className="flex-shrink-0 text-right">
              <span
                className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-extrabold font-mono border ${
                  isHighMatch
                    ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/30 shadow-sm"
                    : "bg-slate-800 text-slate-300 border-white/10"
                }`}
              >
                {isHighMatch && <CheckCircle2 size={12} />}
                <span>{matchPct}% Match</span>
              </span>
            </div>
          )}
        </div>

        {/* Tags & Attributes */}
        <div className="flex flex-wrap gap-2 my-3.5">
          {job.is_remote && (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
              <Wifi size={12} />
              <span>Remoto</span>
            </span>
          )}

          {job.location && !job.is_remote && (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-medium bg-slate-900 text-slate-300 border border-white/5">
              <MapPin size={12} className="text-slate-500" />
              <span>{job.location}</span>
            </span>
          )}

          {job.employment_type && (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-medium bg-slate-900 text-slate-300 border border-white/5">
              <Clock size={12} className="text-slate-500" />
              <span>{job.employment_type}</span>
            </span>
          )}

          {salary && (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-bold bg-amber-500/10 text-amber-400 border border-amber-500/20 font-mono">
              <DollarSign size={12} />
              <span>{salary}</span>
            </span>
          )}
        </div>

        {/* Job Description Excerpt */}
        {job.description && (
          <p className="text-xs text-slate-400 line-clamp-3 leading-relaxed mb-4">{job.description}</p>
        )}

        {/* Required Skills Badges */}
        {job.required_skills.length > 0 && (
          <div className="flex flex-wrap gap-1.5 pt-1">
            {job.required_skills.slice(0, 4).map((skill) => (
              <span
                key={skill}
                className="px-2 py-0.5 rounded-md text-[11px] font-mono bg-slate-900 text-slate-300 border border-white/5"
              >
                {skill}
              </span>
            ))}
            {job.required_skills.length > 4 && (
              <span className="px-2 py-0.5 rounded-md text-[11px] font-mono bg-slate-900 text-slate-500">
                +{job.required_skills.length - 4}
              </span>
            )}
          </div>
        )}
      </div>

      {/* Apply Link / Button */}
      {job.apply_url && (
        <div className="pt-4 border-t border-white/5">
          <a
            href={job.apply_url}
            target="_blank"
            rel="noopener noreferrer"
            id={`apply-${job.id}`}
            className="w-full flex items-center justify-center gap-2 py-2.5 rounded-xl bg-slate-900 hover:bg-emerald-400 hover:text-slate-950 text-white font-semibold text-xs border border-white/10 hover:border-emerald-400 transition-all shadow-sm"
          >
            <span>Ver oferta y postular</span>
            <ExternalLink size={13} />
          </a>
        </div>
      )}
    </article>
  );
}
