import type { TechnologyStack } from "../types";
import { Layers, Database, Cloud, Terminal, CheckSquare, Package } from "lucide-react";

type Props = { tech: TechnologyStack };

const SECTIONS = [
  { key: "frameworks"    as const, label: "Frameworks & Web",     color: "#10B981", icon: Layers },
  { key: "databases"     as const, label: "Bases de Datos & ORMs", color: "#06B6D4", icon: Database },
  { key: "cloud_tools"   as const, label: "Cloud & Storage",       color: "#F59E0B", icon: Cloud },
  { key: "devops_tools"  as const, label: "DevOps & Containers",   color: "#EC4899", icon: Terminal },
  { key: "testing_tools" as const, label: "Testing & QA",          color: "#8B5CF6", icon: CheckSquare },
  { key: "libraries"     as const, label: "Librerías & Utilidades", color: "#6366F1", icon: Package },
] as const;

export function TechStack({ tech }: Props) {
  const filled = SECTIONS.filter((s) => tech[s.key] && tech[s.key].length > 0);
  if (!filled.length) return null;

  return (
    <div className="premium-card rounded-3xl p-6 sm:p-8 space-y-6">
      
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-lg font-bold text-white">Stack Tecnológico Detectado</h3>
          <p className="text-xs text-slate-400 mt-0.5">Herramientas y librerías extraídas de los archivos de dependencias</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6 pt-2">
        {filled.map(({ key, label, color, icon: Icon }) => (
          <div key={key} className="p-5 rounded-2xl bg-slate-900/60 border border-white/5 space-y-3">
            
            <div className="flex items-center gap-2">
              <div 
                className="w-7 h-7 rounded-lg flex items-center justify-center border"
                style={{ backgroundColor: `${color}15`, borderColor: `${color}30`, color }}
              >
                <Icon size={14} />
              </div>
              <span className="text-xs font-bold text-white uppercase tracking-wider">{label}</span>
            </div>

            <div className="flex flex-wrap gap-2 pt-1">
              {tech[key].map((item) => (
                <span
                  key={item}
                  className="px-3 py-1 rounded-xl text-xs font-medium border shadow-sm transition-all"
                  style={{
                    backgroundColor: `${color}10`,
                    borderColor: `${color}25`,
                    color: color,
                  }}
                >
                  {item}
                </span>
              ))}
            </div>

          </div>
        ))}
      </div>

    </div>
  );
}
