import { authApi } from "../services/authApi";
import { 
  Sparkles, 
  ArrowRight, 
  CheckCircle2, 
  Layers, 
  Cpu, 
  Target, 
  BarChart3, 
  Terminal,
  Zap
} from "lucide-react";

const STACK_BADGES = [
  { name: "Python", color: "#38BDF8", bg: "rgba(56, 189, 248, 0.1)" },
  { name: "React", color: "#22D3EE", bg: "rgba(34, 211, 238, 0.1)" },
  { name: "TypeScript", color: "#60A5FA", bg: "rgba(96, 165, 250, 0.1)" },
  { name: "FastAPI", color: "#34D399", bg: "rgba(52, 211, 153, 0.1)" },
  { name: "Docker", color: "#38BDF8", bg: "rgba(56, 189, 248, 0.1)" },
  { name: "PostgreSQL", color: "#818CF8", bg: "rgba(129, 140, 248, 0.1)" },
  { name: "Clean Architecture", color: "#00F59B", bg: "rgba(0, 245, 155, 0.1)" },
  { name: "Go / Gin", color: "#2DD4BF", bg: "rgba(45, 212, 191, 0.1)" },
];

export function LoginPage() {
  return (
    <div className="min-h-screen flex flex-col bg-[#090D16] text-slate-100 selection:bg-emerald-500/30 selection:text-emerald-300">
      
      {/* ── Background Glow Elements ── */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none z-0">
        <div className="absolute -top-40 left-1/2 -translate-x-1/2 w-[850px] h-[550px] bg-gradient-to-b from-emerald-500/15 via-cyan-500/10 to-transparent blur-[120px] rounded-full" />
        <div className="absolute top-[600px] -right-40 w-[600px] h-[500px] bg-indigo-500/10 blur-[130px] rounded-full" />
        <div className="absolute top-[1100px] -left-40 w-[550px] h-[450px] bg-emerald-500/10 blur-[120px] rounded-full" />
        <div 
          className="absolute inset-0 opacity-[0.015]"
          style={{
            backgroundImage: "radial-gradient(#CBD5E1 1px, transparent 1px)",
            backgroundSize: "32px 32px",
          }}
        />
      </div>

      {/* ═══════════════ HEADER ═══════════════ */}
      <header className="relative z-20 border-b border-white/5 bg-[#090D16]/80 backdrop-blur-xl sticky top-0">
        <div className="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
          
          {/* Logo */}
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-emerald-400 to-cyan-500 flex items-center justify-center shadow-lg shadow-emerald-500/20 text-slate-950">
              <Terminal size={20} strokeWidth={2.5} />
            </div>
            <span className="text-xl font-bold tracking-tight text-white flex items-center gap-1.5">
              Dev<span className="text-emerald-400">Match</span>
              <span className="px-2 py-0.5 text-[10px] uppercase font-bold tracking-wider rounded-md bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                AI Engine
              </span>
            </span>
          </div>

          {/* Navigation Links */}
          <nav className="hidden md:flex items-center gap-8 text-sm font-medium text-slate-400">
            <a href="#como-funciona" className="hover:text-white transition-colors">Cómo funciona</a>
            <a href="#dimensiones" className="hover:text-white transition-colors">Dimensiones de evaluación</a>
            <a href="#matching" className="hover:text-white transition-colors">Smart Matching</a>
          </nav>

          {/* Action Button */}
          <a
            href={authApi.loginUrl()}
            className="group flex items-center gap-2.5 px-5 py-2.5 rounded-full bg-white text-slate-950 font-semibold text-sm hover:bg-emerald-400 hover:shadow-lg hover:shadow-emerald-400/25 transition-all duration-300 active:scale-95"
          >
            <GithubIcon size={18} />
            <span>Iniciar con GitHub</span>
            <ArrowRight size={15} className="group-hover:translate-x-0.5 transition-transform" />
          </a>
        </div>
      </header>

      {/* ═══════════════ HERO SECTION ═══════════════ */}
      <section className="relative z-10 pt-16 pb-24 px-6 overflow-hidden">
        <div className="max-w-6xl mx-auto flex flex-col items-center text-center">
          
          {/* Announcement Pill */}
          <div className="inline-flex items-center gap-2.5 px-4 py-2 rounded-full border border-emerald-500/20 bg-emerald-500/10 text-emerald-400 text-xs font-semibold mb-8 backdrop-blur-md shadow-sm">
            <span className="flex h-2 w-2 relative">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
            </span>
            <span>Evaluación técnica de repositorios impulsada por IA</span>
            <span className="text-emerald-500/50">|</span>
            <span className="text-slate-300 font-normal">v1.0 Live</span>
          </div>

          {/* Main Title */}
          <h1 className="text-4xl sm:text-6xl lg:text-7xl font-extrabold text-white tracking-tight leading-[1.1] max-w-4xl mb-8">
            Tu código en GitHub{" "}
            <span className="bg-gradient-to-r from-emerald-400 via-teal-300 to-cyan-400 bg-clip-text text-transparent">
              dice quién eres realmente.
            </span>
          </h1>

          {/* Subtitle */}
          <p className="text-slate-300 text-lg sm:text-xl max-w-2xl font-normal leading-relaxed mb-12">
            Conectamos developers con los empleos que <strong className="text-white font-semibold">exactamente</strong> coinciden con su arquitectura, nivel técnico y frameworks reales, sin filtros obsoletos de CV.
          </p>

          {/* Call to Action Buttons */}
          <div className="flex flex-col sm:flex-row items-center gap-4 mb-16 w-full sm:w-auto">
            <a
              href={authApi.loginUrl()}
              id="hero-github-cta"
              className="w-full sm:w-auto flex items-center justify-center gap-3 px-8 py-4 rounded-2xl bg-gradient-to-r from-emerald-400 to-teal-400 text-slate-950 font-bold text-base shadow-xl shadow-emerald-500/25 hover:shadow-emerald-500/40 hover:scale-[1.02] active:scale-[0.98] transition-all"
            >
              <GithubIcon size={20} />
              <span>Evaluar mi Perfil Gratis</span>
            </a>
            
            <a
              href="#como-funciona"
              className="w-full sm:w-auto flex items-center justify-center gap-2 px-7 py-4 rounded-2xl bg-slate-900/80 hover:bg-slate-800/90 text-slate-200 border border-white/10 text-base font-semibold transition-all hover:border-white/20"
            >
              <span>Explorar arquitectura</span>
            </a>
          </div>

          {/* Trust features */}
          <div className="flex flex-wrap items-center justify-center gap-6 sm:gap-10 text-xs font-medium text-slate-400 mb-20">
            <div className="flex items-center gap-2">
              <CheckCircle2 size={16} className="text-emerald-400" />
              <span>100% Permisos de solo lectura</span>
            </div>
            <div className="flex items-center gap-2">
              <CheckCircle2 size={16} className="text-emerald-400" />
              <span>Detección de Clean Architecture</span>
            </div>
            <div className="flex items-center gap-2">
              <CheckCircle2 size={16} className="text-emerald-400" />
              <span>Jobs directos de LinkedIn & JSearch</span>
            </div>
          </div>

          {/* ── Visual Interactive Showcase (Referencia Deflexai) ── */}
          <div className="w-full max-w-5xl relative mt-4">
            
            {/* Outer Orbit Rings */}
            <div className="relative mx-auto rounded-3xl p-8 sm:p-12 premium-card overflow-hidden">
              
              {/* Background gradient grid */}
              <div className="absolute inset-0 bg-gradient-to-b from-emerald-500/5 via-transparent to-indigo-500/5" />
              
              <div className="relative z-10 flex flex-col items-center">
                
                {/* Central Engine Card */}
                <div className="w-full max-w-2xl bg-[#0F172A]/90 border border-white/15 rounded-2xl p-6 sm:p-8 shadow-2xl shadow-black/60 backdrop-blur-2xl">
                  
                  {/* Top Bar of Card */}
                  <div className="flex items-center justify-between border-b border-white/10 pb-4 mb-6">
                    <div className="flex items-center gap-3">
                      <div className="w-3 h-3 rounded-full bg-rose-500/80" />
                      <div className="w-3 h-3 rounded-full bg-amber-500/80" />
                      <div className="w-3 h-3 rounded-full bg-emerald-500/80" />
                      <span className="text-xs text-slate-400 font-mono ml-2">devmatch-analyzer --deep-scan</span>
                    </div>
                    <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                      Score: 92.4 / 100
                    </span>
                  </div>

                  {/* Body of Simulated Analysis */}
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-left mb-6">
                    <div className="bg-slate-900/60 border border-white/5 rounded-xl p-4">
                      <span className="text-[11px] font-mono text-slate-400 uppercase tracking-wider block mb-1">Seniority</span>
                      <span className="text-base font-bold text-white">Senior Fullstack</span>
                      <span className="text-xs text-emerald-400 block mt-1">Top 5% Talent</span>
                    </div>

                    <div className="bg-slate-900/60 border border-white/5 rounded-xl p-4">
                      <span className="text-[11px] font-mono text-slate-400 uppercase tracking-wider block mb-1">Arquitectura</span>
                      <span className="text-base font-bold text-cyan-400">Clean / Hexagonal</span>
                      <span className="text-xs text-slate-400 block mt-1">Domain-Driven</span>
                    </div>

                    <div className="bg-slate-900/60 border border-white/5 rounded-xl p-4">
                      <span className="text-[11px] font-mono text-slate-400 uppercase tracking-wider block mb-1">Stack Matching</span>
                      <span className="text-base font-bold text-indigo-400">24 Ofertas</span>
                      <span className="text-xs text-slate-400 block mt-1">Remoto Global</span>
                    </div>
                  </div>

                  {/* Skills Pills in Showcase */}
                  <div className="flex flex-wrap gap-2 pt-2">
                    {STACK_BADGES.map((b) => (
                      <span 
                        key={b.name}
                        className="px-3 py-1 rounded-lg text-xs font-medium border"
                        style={{ color: b.color, backgroundColor: b.bg, borderColor: `${b.color}30` }}
                      >
                        {b.name}
                      </span>
                    ))}
                  </div>

                </div>

                {/* Floating highlights around card */}
                <div className="hidden sm:flex absolute -left-4 top-1/4 animate-float-slow bg-slate-900/90 border border-emerald-500/30 p-3.5 rounded-2xl shadow-xl backdrop-blur-md items-center gap-3">
                  <div className="w-9 h-9 rounded-xl bg-emerald-500/20 text-emerald-400 flex items-center justify-center">
                    <Zap size={18} />
                  </div>
                  <div className="text-left">
                    <p className="text-xs text-slate-400 font-medium">Calidad de Código</p>
                    <p className="text-sm font-bold text-white">98% Conventional Commits</p>
                  </div>
                </div>

                <div className="hidden sm:flex absolute -right-4 bottom-1/4 animate-float-reverse bg-slate-900/90 border border-indigo-500/30 p-3.5 rounded-2xl shadow-xl backdrop-blur-md items-center gap-3">
                  <div className="w-9 h-9 rounded-xl bg-indigo-500/20 text-indigo-400 flex items-center justify-center">
                    <Target size={18} />
                  </div>
                  <div className="text-left">
                    <p className="text-xs text-slate-400 font-medium">Job Compatibility</p>
                    <p className="text-sm font-bold text-white">$90k - $140k USD / Remoto</p>
                  </div>
                </div>

              </div>

            </div>
          </div>

        </div>
      </section>

      {/* ═══════════════ HOW IT WORKS ═══════════════ */}
      <section id="como-funciona" className="relative z-10 py-24 border-t border-white/5 bg-[#0D121F]/60">
        <div className="max-w-6xl mx-auto px-6">
          
          <div className="text-center max-w-2xl mx-auto mb-16">
            <span className="text-xs uppercase font-bold tracking-widest text-emerald-400 bg-emerald-500/10 px-3.5 py-1.5 rounded-full border border-emerald-500/20">
              Paso a Paso
            </span>
            <h2 className="text-3xl sm:text-4xl font-bold text-white mt-4 mb-4">
              Una plataforma inteligente creada para ingenieros de software
            </h2>
            <p className="text-slate-400 text-base leading-relaxed">
              Analizamos a fondo tu código, tus estructuras y tu historial para darte una evaluación objetiva.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            
            {/* Step 1 */}
            <div className="premium-card rounded-2xl p-8 relative flex flex-col justify-between">
              <div>
                <div className="w-12 h-12 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 flex items-center justify-center mb-6">
                  <GithubIcon size={24} />
                </div>
                <span className="text-xs font-mono font-bold text-slate-500 uppercase tracking-widest">01 / Autenticación</span>
                <h3 className="text-xl font-bold text-white mt-2 mb-3">Conexión Segura OAuth</h3>
                <p className="text-sm text-slate-400 leading-relaxed">
                  Ingresas con tu cuenta de GitHub de forma instantánea. No almacenamos contraseñas ni tokens permanentes.
                </p>
              </div>
            </div>

            {/* Step 2 */}
            <div className="premium-card rounded-2xl p-8 relative flex flex-col justify-between">
              <div>
                <div className="w-12 h-12 rounded-xl bg-cyan-500/10 border border-cyan-500/20 text-cyan-400 flex items-center justify-center mb-6">
                  <Cpu size={24} />
                </div>
                <span className="text-xs font-mono font-bold text-slate-500 uppercase tracking-widest">02 / Análisis Profundo</span>
                <h3 className="text-xl font-bold text-white mt-2 mb-3">Heurísticas & AST Parsing</h3>
                <p className="text-sm text-slate-400 leading-relaxed">
                  Evaluamos patrones (Clean Architecture, MVC, Hexagonal), frameworks, bases de datos y la consistencia de tus commits.
                </p>
              </div>
            </div>

            {/* Step 3 */}
            <div className="premium-card rounded-2xl p-8 relative flex flex-col justify-between">
              <div>
                <div className="w-12 h-12 rounded-xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center mb-6">
                  <Target size={24} />
                </div>
                <span className="text-xs font-mono font-bold text-slate-500 uppercase tracking-widest">03 / Match Real de Empleo</span>
                <h3 className="text-xl font-bold text-white mt-2 mb-3">Conexión con Vacantes</h3>
                <p className="text-sm text-slate-400 leading-relaxed">
                  Encontramos empleos activos que requieren exactamente tu stack, ordenados de mayor a menor compatibilidad técnica.
                </p>
              </div>
            </div>

          </div>
        </div>
      </section>

      {/* ═══════════════ DIMENSIONS BENTO GRID ═══════════════ */}
      <section id="dimensiones" className="relative z-10 py-24 border-t border-white/5">
        <div className="max-w-6xl mx-auto px-6">
          
          <div className="text-center max-w-2xl mx-auto mb-16">
            <span className="text-xs uppercase font-bold tracking-widest text-indigo-400 bg-indigo-500/10 px-3.5 py-1.5 rounded-full border border-indigo-500/20">
              Evaluación Objetiva
            </span>
            <h2 className="text-3xl sm:text-4xl font-bold text-white mt-4 mb-4">
              6 Dimensiones para calcular tu Seniority Real
            </h2>
            <p className="text-slate-400 text-base">
              Un score ponderado de 0 a 100 basado en métricas comprobables en tus repositorios.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            
            <DimensionItem 
              icon={BarChart3}
              title="Lenguajes de Programación"
              weight="25% del Score"
              desc="Distribución real de bytes, diversidad de stack y dominio del lenguaje principal."
              color="#10B981"
            />

            <DimensionItem 
              icon={Zap}
              title="Actividad & Consistencia"
              weight="20% del Score"
              desc="Frecuencia de commits, rachas activas y contribuciones en el último año."
              color="#06B6D4"
            />

            <DimensionItem 
              icon={CheckCircle2}
              title="Calidad de Código"
              weight="20% del Score"
              desc="Presencia de tests unitarios, CI/CD pipelines, linting y conventional commits."
              color="#8B5CF6"
            />

            <DimensionItem 
              icon={Layers}
              title="Amplitud Tecnológica"
              weight="20% del Score"
              desc="Bases de datos (SQL/NoSQL), herramientas Cloud, ORMs y librerías modernas."
              color="#F59E0B"
            />

            <DimensionItem 
              icon={Cpu}
              title="Patrones de Arquitectura"
              weight="10% del Score"
              desc="Detección de Clean Architecture, Modular Monolith, Microservicios o Hexagonal."
              color="#EC4899"
            />

            <DimensionItem 
              icon={Sparkles}
              title="Idioma & Estándar Global"
              weight="5% del Score"
              desc="Uso de inglés en nombres de variables, funciones y documentación para el mercado global."
              color="#6366F1"
            />

          </div>

        </div>
      </section>

      {/* ═══════════════ FINAL CTA ═══════════════ */}
      <section className="relative z-10 py-20 px-6 border-t border-white/5">
        <div className="max-w-4xl mx-auto text-center rounded-3xl p-10 sm:p-16 premium-card border-emerald-500/20 relative overflow-hidden">
          
          <div className="absolute inset-0 bg-gradient-to-r from-emerald-500/10 via-teal-500/10 to-indigo-500/10" />
          
          <div className="relative z-10">
            <h2 className="text-3xl sm:text-5xl font-extrabold text-white tracking-tight mb-6">
              Descubre tu verdadero perfil técnico hoy.
            </h2>
            <p className="text-slate-300 text-base sm:text-lg max-w-xl mx-auto mb-8 font-normal">
              Únete a miles de desarrolladores que ya encontraron su match ideal con salarios competitivos basados en su talento real.
            </p>
            <a
              href={authApi.loginUrl()}
              className="inline-flex items-center gap-3 px-9 py-4 rounded-2xl bg-emerald-400 hover:bg-emerald-300 text-slate-950 font-bold text-base shadow-xl shadow-emerald-500/30 hover:scale-105 active:scale-95 transition-all"
            >
              <GithubIcon size={20} />
              <span>Conectar con GitHub Ahora</span>
            </a>
          </div>

        </div>
      </section>

      {/* ═══════════════ FOOTER ═══════════════ */}
      <footer className="relative z-10 border-t border-white/5 py-8 px-6 text-center bg-[#090D16]">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-500">
          <p>© 2026 DevMatch Inc. Diseñado para la comunidad developer global.</p>
          <div className="flex items-center gap-6">
            <a href="#como-funciona" className="hover:text-slate-300">Términos</a>
            <a href="#como-funciona" className="hover:text-slate-300">Privacidad</a>
            <a href="https://github.com" target="_blank" rel="noreferrer" className="hover:text-slate-300">GitHub</a>
          </div>
        </div>
      </footer>

    </div>
  );
}

/* ── Helper Components ── */
function DimensionItem({ 
  icon: Icon, 
  title, 
  weight, 
  desc, 
  color 
}: { 
  icon: typeof BarChart3; 
  title: string; 
  weight: string; 
  desc: string; 
  color: string;
}) {
  return (
    <div className="premium-card rounded-2xl p-6 flex flex-col justify-between hover:border-white/20 transition-all">
      <div>
        <div className="flex items-center justify-between mb-4">
          <div 
            className="w-10 h-10 rounded-xl flex items-center justify-center border"
            style={{ backgroundColor: `${color}15`, borderColor: `${color}30`, color }}
          >
            <Icon size={20} />
          </div>
          <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-slate-800 text-slate-300 border border-white/5">
            {weight}
          </span>
        </div>
        <h3 className="text-base font-bold text-white mb-2">{title}</h3>
        <p className="text-xs text-slate-400 leading-relaxed">{desc}</p>
      </div>
    </div>
  );
}

function GithubIcon({ size = 18 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
      <path d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.531 1.032 1.531 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0 1 12 6.844a9.59 9.59 0 0 1 2.504.337c1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.02 10.02 0 0 0 22 12.017C22 6.484 17.522 2 12 2Z"/>
    </svg>
  );
}
