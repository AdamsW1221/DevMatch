"""
DevMatch — Job Matcher Service (Caso de Uso)
Usa el ProfileScore para generar queries de búsqueda de empleo
y rankear los resultados por relevancia y seniority estricto al perfil del usuario.
"""
import logging
import re
from app.domain.entities.job import Job
from app.domain.entities.profile_analysis import ProfileScore
from app.domain.interfaces.jobs_port import JobsPort
from app.infrastructure.jobs.helpers import JUNIOR_KEYWORDS, NON_TECH_ROLES, SENIOR_KEYWORDS

logger = logging.getLogger(__name__)


class JobMatcher:
    """Orquesta la búsqueda y ranking de empleos según el perfil evaluado."""

    def __init__(self, jobs_client: JobsPort) -> None:
        self._jobs = jobs_client

    async def find_matches(
        self,
        score: ProfileScore,
        location: str = "remote",
        page: int = 1,
        page_size: int = 12,
    ) -> tuple[list[Job], int]:
        """
        Matching Inteligente sincronizado con las estadísticas del perfil:
        1. Extrae lenguajes, frameworks y seniority del usuario.
        2. Genera búsquedas específicas (ej: Python, Django, FastAPI, React, etc.).
        3. Aplica filtro estricto de seniority (si es Junior descarta ofertas Senior/Lead/Staff).
        4. Evalúa coincidencia exacta de tecnologías y calcula el match score.
        5. Retorna (lista_paginada, total_encontrados).
        """
        user_seniority = (score.seniority_label or "junior").lower()
        is_junior = "junior" in user_seniority or "entry" in user_seniority
        is_mid = "mid" in user_seniority

        queries = self._build_targeted_queries(score)
        seen_keys: set[str] = set()
        matched_jobs: list[Job] = []

        # Descargar ofertas para las queries generadas por su stack
        for query in queries:
            try:
                raw_jobs = await self._jobs.search(query=query, location=location, num_pages=1)
                for job in raw_jobs:
                    norm_title = "".join(ch for ch in job.title.lower() if ch.isalnum())
                    norm_comp = "".join(ch for ch in job.company.lower() if ch.isalnum())
                    key = f"{norm_title}_{norm_comp}"

                    if key in seen_keys:
                        continue

                    title_lower = job.title.lower()

                    # 1. Filtro estricto de Seniority según las estadísticas
                    if is_junior and any(sk in title_lower for sk in SENIOR_KEYWORDS):
                        continue
                    if is_mid and any(sk in title_lower for sk in {"lead", "principal", "architect", "director", "head of", "staff"}):
                        continue

                    # 2. Filtro de roles ajenos
                    if any(er in title_lower for er in NON_TECH_ROLES):
                        continue

                    # 3. Calcular Match Score con las tecnologías y rol del usuario
                    match_score, is_relevant = self._evaluate_relevance(job, score)

                    if is_relevant:
                        seen_keys.add(key)
                        job.match_score = match_score
                        matched_jobs.append(job)

            except Exception as exc:
                logger.warning("Job search failed for query '%s': %s", query, exc)

        # Ordenar por match_score descendente
        matched_jobs.sort(key=lambda j: j.match_score or 0, reverse=True)

        total_count = len(matched_jobs)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_jobs = matched_jobs[start_idx:end_idx]

        return paginated_jobs, total_count

    async def search_manual(
        self,
        query: str,
        location: str = "remote",
        page: int = 1,
        page_size: int = 12,
    ) -> tuple[list[Job], int]:
        """
        Búsqueda manual libre (sin filtro de perfil):
        Devuelve todas las ofertas que coincidan con los términos ingresados por el usuario.
        """
        jobs = await self._jobs.search(query=query, location=location)
        clean_terms = [t.lower() for t in query.split() if len(t) > 1]

        for job in jobs:
            text = f"{job.title} {job.description} {' '.join(job.required_skills)}".lower()
            hits = sum(1 for term in clean_terms if term in text)
            job.match_score = round(min(70.0 + (hits * 8.0), 98.0), 1)

        jobs.sort(key=lambda j: j.match_score or 0, reverse=True)

        total_count = len(jobs)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_jobs = jobs[start_idx:end_idx]

        return paginated_jobs, total_count

    # ── Internals ────────────────────────────────────────────────────────────────

    @staticmethod
    def _build_targeted_queries(score: ProfileScore) -> list[str]:
        """Construye queries de búsqueda precisas a partir del stack de la persona."""
        keywords = [k for k in score.search_keywords if "(" not in k and ")" not in k and len(k.strip()) > 1]
        roles = score.recommended_roles

        queries: list[str] = []

        # 1. Combinar lenguajes / frameworks clave (ej: "Python", "FastAPI", "React", "Django")
        for kw in keywords[:4]:
            queries.append(f"{kw} developer")

        # 2. Rol sugerido principal (ej: "Frontend Developer", "Fullstack Developer")
        for role in roles[:2]:
            clean_role = role.split("(")[0].strip()
            queries.append(clean_role)

        if not queries:
            queries = ["software developer", "fullstack developer", "frontend developer", "backend developer"]

        # Evitar duplicados manteniendo orden
        seen: set[str] = set()
        unique_queries = []
        for q in queries:
            q_clean = q.strip().lower()
            if q_clean not in seen:
                seen.add(q_clean)
                unique_queries.append(q)

        return unique_queries[:5]

    @staticmethod
    def _evaluate_relevance(job: Job, score: ProfileScore) -> tuple[float, bool]:
        """
        Evalúa si una vacante coincide con el perfil depurado del usuario y calcula el match score.
        """
        title_lower = (job.title or "").lower()
        desc_lower = (job.description or "").lower()
        skills_lower = " ".join(job.required_skills).lower()
        full_text = f"{title_lower} {desc_lower} {skills_lower}"

        user_keywords = [kw.lower() for kw in score.search_keywords if len(kw.strip()) > 1]
        user_roles = [r.split("(")[0].strip().lower() for r in score.recommended_roles]

        # 1. Coincidencia de roles recomendados en el título
        role_match = any(role in title_lower for role in user_roles)
        generic_dev_match = any(
            term in title_lower
            for term in ["developer", "engineer", "software", "programmer", "fullstack", "frontend", "backend", "web"]
        )

        # 2. Coincidencia de tecnologías en la oferta
        matched_techs = [kw for kw in user_keywords if kw in full_text]
        tech_hits = len(matched_techs)

        # Criterio estricto de relevancia:
        # Debe coincidir en el rol o al menos una tecnología clave detectada en su perfil
        if not role_match and not generic_dev_match and tech_hits == 0:
            return 0.0, False

        if not generic_dev_match and tech_hits == 0:
            return 0.0, False

        # Cálculo del Match Score Ponderado:
        # Base según coincidencia de rol (35%)
        score_val = 40.0
        if role_match:
            score_val += 25.0
        elif generic_dev_match:
            score_val += 15.0

        # Puntos por tecnologías coincidentes (hasta 30%)
        if user_keywords:
            tech_ratio = tech_hits / len(user_keywords)
            score_val += min(tech_ratio * 30.0, 30.0)

        # Bonificación por nivel Junior si el puesto es explícitamente junior / entry level
        if "junior" in score.seniority_label.lower():
            if any(term in title_lower for term in JUNIOR_KEYWORDS):
                score_val += 15.0
            else:
                score_val += 5.0

        # Bonificación por remoto
        if job.is_remote:
            score_val += 5.0

        final_score = round(min(max(score_val, 55.0), 98.0), 1)
        return final_score, True
