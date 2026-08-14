"""
DevMatch — Evaluator Service (Caso de Uso)
Transforma un ProfileAnalysis en un ProfileScore ponderado.
"""
from app.domain.entities.profile_analysis import (
    ActivityLevel,
    ArchitecturePattern,
    CodeLanguage,
    ProfileAnalysis,
    ScoreDimension,
)
from app.domain.entities.profile_analysis import ProfileScore


# ── Pesos de cada dimensión (deben sumar 1.0) ────────────────────────────────
_WEIGHTS = {
    "languages": 0.25,
    "activity": 0.20,
    "code_quality": 0.20,
    "technology_breadth": 0.20,
    "architecture": 0.10,
    "code_language": 0.05,
}


class Evaluator:
    """Calcula el score técnico de un desarrollador a partir de su análisis."""

    def evaluate(self, analysis: ProfileAnalysis) -> ProfileScore:
        lang_dim = self._score_languages(analysis)
        activity_dim = self._score_activity(analysis)
        quality_dim = self._score_code_quality(analysis)
        tech_dim = self._score_technology(analysis)
        arch_dim = self._score_architecture(analysis)
        lang_detect_dim = self._score_code_language(analysis)

        overall = round(
            lang_dim.score * _WEIGHTS["languages"]
            + activity_dim.score * _WEIGHTS["activity"]
            + quality_dim.score * _WEIGHTS["code_quality"]
            + tech_dim.score * _WEIGHTS["technology_breadth"]
            + arch_dim.score * _WEIGHTS["architecture"]
            + lang_detect_dim.score * _WEIGHTS["code_language"],
            2,
        )

        seniority = self._label_seniority(overall, analysis)
        roles = self._recommended_roles(analysis)
        keywords = self._build_search_keywords(analysis)

        return ProfileScore(
            overall=overall,
            languages=lang_dim,
            activity=activity_dim,
            code_quality=quality_dim,
            technology_breadth=tech_dim,
            architecture=arch_dim,
            code_language=lang_detect_dim,
            seniority_label=seniority,
            recommended_roles=roles,
            search_keywords=keywords,
        )

    # ── Dimensiones individuales ─────────────────────────────────────────────────

    def _score_languages(self, a: ProfileAnalysis) -> ScoreDimension:
        dist = a.languages.distribution
        unique = len(dist)
        # Score base por variedad
        variety_score = min(unique * 10, 50)
        # Bonus por lenguaje primario de alta demanda
        top_langs = {"Python", "TypeScript", "Go", "Rust", "Kotlin", "Java", "JavaScript"}
        primary_bonus = 30 if a.languages.primary in top_langs else 15
        # Bonus por profundidad (top lenguaje > 50%)
        top_pct = max(dist.values()) if dist else 0
        depth_bonus = 20 if top_pct >= 50 else 10 if top_pct >= 30 else 0

        score = min(variety_score + primary_bonus + depth_bonus, 100)
        return ScoreDimension(
            score=float(score),
            weight=_WEIGHTS["languages"],
            label="Lenguajes de Programación",
            breakdown={
                "lenguajes_únicos": str(unique),
                "lenguaje_principal": a.languages.primary,
                "distribución_top": str({k: f"{v}%" for k, v in list(dist.items())[:5]}),
            },
        )

    def _score_activity(self, a: ProfileAnalysis) -> ScoreDimension:
        act = a.activity
        level_map = {
            ActivityLevel.LOW: 20,
            ActivityLevel.MEDIUM: 50,
            ActivityLevel.HIGH: 75,
            ActivityLevel.VERY_HIGH: 95,
        }
        base = float(level_map[act.level])
        streak_bonus = min(act.longest_streak_days / 3, 5)
        score = min(base + streak_bonus, 100)
        return ScoreDimension(
            score=round(score, 2),
            weight=_WEIGHTS["activity"],
            label="Actividad y Consistencia",
            breakdown={
                "contribuciones_año": str(act.total_contributions_last_year),
                "promedio_commits_semana": str(act.average_commits_per_week),
                "racha_más_larga": f"{act.longest_streak_days} días",
                "nivel": act.level.value,
            },
        )

    def _score_code_quality(self, a: ProfileAnalysis) -> ScoreDimension:
        q = a.code_quality
        score = 0.0
        score += 20 if q.has_readme else 0
        score += 20 if q.has_tests else 0
        score += 20 if q.has_ci_cd else 0
        score += 15 if q.has_linting_config else 0
        score += 10 if q.has_conventional_commits else 0
        score += q.descriptive_naming_score * 15
        return ScoreDimension(
            score=min(score, 100),
            weight=_WEIGHTS["code_quality"],
            label="Calidad del Código",
            breakdown={
                "readme": str(q.has_readme),
                "tests": str(q.has_tests),
                "ci_cd": str(q.has_ci_cd),
                "linting": str(q.has_linting_config),
                "naming_score": f"{q.descriptive_naming_score:.0%}",
            },
        )

    def _score_technology(self, a: ProfileAnalysis) -> ScoreDimension:
        tech = a.technologies
        count = (
            len(tech.frameworks) + len(tech.libraries)
            + len(tech.databases) + len(tech.cloud_tools)
            + len(tech.testing_tools) + len(tech.devops_tools)
        )
        score = min(count * 8, 100)
        return ScoreDimension(
            score=float(score),
            weight=_WEIGHTS["technology_breadth"],
            label="Amplitud Tecnológica",
            breakdown={
                "frameworks": ", ".join(tech.frameworks[:5]) or "—",
                "bases_de_datos": ", ".join(tech.databases) or "—",
                "cloud": ", ".join(tech.cloud_tools) or "—",
                "devops": ", ".join(tech.devops_tools) or "—",
                "total_tecnologías": str(count),
            },
        )

    def _score_architecture(self, a: ProfileAnalysis) -> ScoreDimension:
        patterns = a.architecture_patterns
        arch_scores = {
            ArchitecturePattern.CLEAN: 100,
            ArchitecturePattern.HEXAGONAL: 100,
            ArchitecturePattern.MICROSERVICES: 85,
            ArchitecturePattern.LAYERED: 70,
            ArchitecturePattern.FEATURE_BASED: 65,
            ArchitecturePattern.MVC: 55,
            ArchitecturePattern.MONOLITHIC: 30,
            ArchitecturePattern.UNKNOWN: 10,
        }
        if not patterns:
            score = 10.0
        else:
            score = float(max(arch_scores.get(p, 10) for p in patterns))
        return ScoreDimension(
            score=score,
            weight=_WEIGHTS["architecture"],
            label="Patrones de Arquitectura",
            breakdown={"patrones_detectados": ", ".join(p.value for p in patterns)},
        )

    def _score_code_language(self, a: ProfileAnalysis) -> ScoreDimension:
        lang_scores = {
            CodeLanguage.ENGLISH: 100,
            CodeLanguage.MIXED: 60,
            CodeLanguage.SPANISH: 30,
            CodeLanguage.UNKNOWN: 50,
        }
        score = float(lang_scores[a.code_language])
        return ScoreDimension(
            score=score,
            weight=_WEIGHTS["code_language"],
            label="Idioma del Código",
            breakdown={
                "idioma_detectado": a.code_language.value,
                "nota": "El inglés es el estándar de la industria global",
            },
        )

    # ── Seniority & Roles ─────────────────────────────────────────────────────────

    @staticmethod
    def _label_seniority(overall: float, a: ProfileAnalysis) -> str:
        act = a.activity
        total = act.total_contributions_last_year

        if overall >= 80 and total >= 1000:
            return "Lead / Arquitecto"
        if overall >= 65 and total >= 500:
            return "Senior Developer"
        if overall >= 45 and total >= 100:
            return "Mid-Level Developer"
        return "Junior Developer"

    @staticmethod
    def _recommended_roles(a: ProfileAnalysis) -> list[str]:
        roles: list[str] = []
        tech = a.technologies
        primary = a.languages.primary

        frontend_fw = {"React", "Vue.js", "Angular", "Next.js", "Svelte", "Nuxt.js"}
        backend_fw = {"FastAPI", "Django", "Flask", "Express.js", "NestJS", "Spring Boot", "Gin"}
        mobile_fw = {"React Native", "Flutter"}

        has_frontend = bool(set(tech.frameworks) & frontend_fw)
        has_backend = bool(set(tech.frameworks) & backend_fw)
        has_mobile = bool(set(tech.frameworks) & mobile_fw)
        has_db = bool(tech.databases)
        has_cloud = bool(tech.cloud_tools)
        has_devops = bool(tech.devops_tools)

        if has_frontend and has_backend:
            roles.append("Fullstack Developer")
        if has_frontend:
            roles.append("Frontend Developer")
        if has_backend:
            roles.append(f"Backend Developer ({primary})")
        if has_mobile:
            roles.append("Mobile Developer")
        if has_cloud and has_devops:
            roles.append("DevOps / Cloud Engineer")
        if primary in {"Python"} and has_db:
            roles.append("Data Engineer")
        if primary in {"Rust", "C", "C++"}:
            roles.append("Systems Engineer")

        return roles[:4] if roles else [f"{primary} Developer"]

    @staticmethod
    def _build_search_keywords(a: ProfileAnalysis) -> list[str]:
        keywords: list[str] = []
        keywords.append(a.languages.primary)
        keywords.extend(a.technologies.frameworks[:3])
        keywords.extend(a.technologies.databases[:2])
        if a.technologies.cloud_tools:
            keywords.append("cloud")
        if a.technologies.devops_tools:
            keywords.append("devops")
        return list(dict.fromkeys(keywords))[:8]  # unique, ordered
