"""
DevMatch — Job Matcher Service (Caso de Uso)
Usa el ProfileScore para generar queries de búsqueda de empleo
y rankear los resultados por relevancia al perfil del usuario.
"""
import logging

from app.domain.entities.job import Job
from app.domain.entities.profile_analysis import ProfileScore
from app.domain.interfaces.jobs_port import JobsPort

logger = logging.getLogger(__name__)

# Puntaje de match por coincidencia de skill en descripción
_SKILL_MATCH_WEIGHT = 10.0


class JobMatcher:
    """Orquesta la búsqueda y ranking de empleos según el perfil evaluado."""

    def __init__(self, jobs_client: JobsPort) -> None:
        self._jobs = jobs_client

    async def find_matches(
        self,
        score: ProfileScore,
        location: str = "remote",
        max_results: int = 20,
    ) -> list[Job]:
        """
        Genera múltiples queries desde el score y consolida los resultados
        eliminando duplicados y ordenando por match_score.
        """
        queries = self._build_queries(score)
        seen_ids: set[str] = set()
        all_jobs: list[Job] = []

        for query in queries[:3]:  # max 3 queries para respetar rate limits
            try:
                jobs = await self._jobs.search(query=query, location=location, num_pages=1)
                for job in jobs:
                    if job.id not in seen_ids:
                        seen_ids.add(job.id)
                        job.match_score = self._compute_match_score(job, score)
                        all_jobs.append(job)
            except Exception as exc:
                logger.warning("Job search failed for query '%s': %s", query, exc)

        # Ordenar por match_score descendente
        all_jobs.sort(key=lambda j: j.match_score or 0, reverse=True)
        return all_jobs[:max_results]

    async def search_manual(
        self,
        query: str,
        location: str = "remote",
    ) -> list[Job]:
        """Búsqueda manual libre sin usar el score."""
        return await self._jobs.search(query=query, location=location)

    # ── Internals ────────────────────────────────────────────────────────────────

    @staticmethod
    def _build_queries(score: ProfileScore) -> list[str]:
        """Construye queries de búsqueda a partir del score del perfil."""
        keywords = score.search_keywords
        roles = score.recommended_roles
        seniority = score.seniority_label.split("/")[0].strip()  # "Senior Developer"

        queries: list[str] = []

        # Query 1: Rol principal + top keywords
        if roles:
            primary_role = roles[0]
            top_kw = " ".join(keywords[:3])
            queries.append(f"{primary_role} {top_kw}")

        # Query 2: Seniority + lenguaje principal
        if keywords:
            queries.append(f"{seniority} {keywords[0]} developer")

        # Query 3: Keywords técnicas específicas
        if len(keywords) >= 3:
            queries.append(" ".join(keywords[2:6]))

        return queries if queries else ["software developer"]

    @staticmethod
    def _compute_match_score(job: Job, score: ProfileScore) -> float:
        """
        Calcula un score de compatibilidad entre una oferta y el perfil.
        Busca coincidencias de keywords en título, descripción y skills requeridos.
        """
        text = " ".join([
            (job.title or "").lower(),
            (job.description or "").lower(),
            " ".join(job.required_skills).lower(),
        ])

        hits = sum(
            1 for kw in score.search_keywords
            if kw.lower() in text
        )

        base = (hits / max(len(score.search_keywords), 1)) * 70
        # Bonus por remote
        remote_bonus = 10 if job.is_remote else 0
        # Bonus por salary info disponible
        salary_bonus = 5 if job.salary_min else 0

        return round(min(base + remote_bonus + salary_bonus, 100), 2)
