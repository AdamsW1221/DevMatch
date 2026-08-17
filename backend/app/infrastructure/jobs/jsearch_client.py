"""
DevMatch — Multi-Provider Jobs Client (Adaptador)
Implementa JobsPort con estrategia de alta disponibilidad y filtros
estrictos de calidad técnica para desarrollo de software.
"""
import html
import logging
import re
from typing import Any

import httpx

from app.core.config import get_settings
from app.domain.entities.job import Job
from app.domain.interfaces.jobs_port import JobsPort

logger = logging.getLogger(__name__)
settings = get_settings()

# Palabras clave que identifican inequívocamente puestos que NO son de desarrollo
_NON_TECH_ROLES = {
    "sales", "representative", "graphic", "designer", "marketing", 
    "content reviewer", "office assistant", "deduplication", "account executive",
    "customer support", "recruiter", "hr ", "financial", "writer", "copywriter",
    "patient care", "service desk", "support jedi", "data labeling", "telemarketing",
    "media buyer", "social media", "call center", "accountant", "receptionist",
    "manager", "director", "head of", "vp of"
}

# Palabras clave indispensables para un puesto de software
_TECH_ROLE_KEYWORDS = {
    "developer", "engineer", "frontend", "backend", "fullstack", "full-stack",
    "front-end", "back-end", "software", "programmer", "react", "python",
    "javascript", "typescript", "node", "fastapi", "devops", "cloud", "golang",
    "django", "vue", "angular", "c#", "dotnet", ".net", "java", "kotlin", "mobile",
    "ios", "android", "qa engineer", "sre"
}


class JSearchClient(JobsPort):
    """Adaptador multi-fuente para búsqueda de ofertas de software development."""

    _JSEARCH_URL = "https://jsearch.p.rapidapi.com/search"
    _REMOTIVE_URL = "https://remotive.com/api/remote-jobs"
    _ARBEITNOW_URL = "https://www.arbeitnow.com/api/job-board-api"

    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self._client = client or httpx.AsyncClient(timeout=12.0)

    @property
    def _jsearch_headers(self) -> dict[str, str]:
        return {
            "X-RapidAPI-Key": settings.rapidapi_key,
            "X-RapidAPI-Host": settings.rapidapi_host,
        }

    async def search(
        self,
        query: str,
        location: str = "remote",
        num_pages: int = 1,
    ) -> list[Job]:
        """
        Ejecuta la búsqueda de empleos en múltiples fuentes y filtra únicamente
        roles auténticos de desarrollo y tecnología.
        """
        jobs: list[Job] = []

        # 1. Remotive API con categoría específica software-dev
        try:
            remotive_jobs = await self._search_remotive(query, location)
            if remotive_jobs:
                jobs.extend(remotive_jobs)
        except Exception as exc:
            logger.warning("Remotive API search failed for '%s': %s", query, exc)

        # 2. Arbeitnow API (Vacantes tech internacionales)
        try:
            arbeitnow_jobs = await self._search_arbeitnow(query, location)
            if arbeitnow_jobs:
                jobs.extend(arbeitnow_jobs)
        except Exception as exc:
            logger.warning("Arbeitnow API search failed for '%s': %s", query, exc)

        # 3. JSearch RapidAPI como complemento si hay pocos resultados
        if len(jobs) < 5 and settings.rapidapi_key:
            try:
                jsearch_jobs = await self._search_jsearch(query, location, num_pages)
                if jsearch_jobs:
                    jobs.extend(jsearch_jobs)
            except Exception as exc:
                logger.warning("JSearch API call failed for '%s': %s", query, exc)

        # Deduplicación y filtro estricto de roles de desarrollo de software
        unique_jobs: list[Job] = []
        seen: set[str] = set()
        
        for j in jobs:
            if not self._is_valid_software_job(j.title, j.description):
                continue

            key = f"{j.title.lower()}_{j.company.lower()}"
            if key not in seen:
                seen.add(key)
                unique_jobs.append(j)

        return unique_jobs

    async def _search_remotive(self, query: str, location: str) -> list[Job]:
        """Busca en Remotive filtrando por la categoría software-dev."""
        clean_query = self._sanitize_query(query)
        params: dict[str, Any] = {
            "category": "software-dev",
            "limit": 30,
        }
        if clean_query:
            params["search"] = clean_query

        resp = await self._client.get(self._REMOTIVE_URL, params=params)
        if resp.status_code != 200:
            return []

        data = resp.json().get("jobs", [])
        return [self._map_remotive(item) for item in data]

    async def _search_arbeitnow(self, query: str, location: str) -> list[Job]:
        """Busca en Arbeitnow y filtra por coincidencia de términos tech."""
        resp = await self._client.get(self._ARBEITNOW_URL)
        if resp.status_code != 200:
            return []

        data = resp.json().get("data", [])
        clean_terms = [t.lower() for t in self._sanitize_query(query).split() if len(t) > 2]
        
        filtered = []
        for item in data:
            title_desc = f"{item.get('title', '')} {item.get('description', '')} {' '.join(item.get('tags', []))}".lower()
            if not clean_terms or any(term in title_desc for term in clean_terms):
                filtered.append(self._map_arbeitnow(item))
                if len(filtered) >= 25:
                    break

        return filtered

    async def _search_jsearch(self, query: str, location: str, num_pages: int) -> list[Job]:
        """Busca en JSearch RapidAPI."""
        resp = await self._client.get(
            self._JSEARCH_URL,
            headers=self._jsearch_headers,
            params={
                "query": f"{query} developer {location}".strip(),
                "num_pages": str(num_pages),
                "date_posted": "month",
            },
        )
        if resp.status_code != 200:
            return []
        raw = resp.json().get("data", [])
        return [self._map_jsearch(item) for item in raw]

    @staticmethod
    def _is_valid_software_job(title: str, description: str | None = None) -> bool:
        """Verifica que el título y la descripción correspondan a un trabajo de desarrollo de software."""
        t = title.lower()
        
        # 1. Descartar si el título contiene roles no técnicos
        if any(non_tech in t for non_tech in _NON_TECH_ROLES):
            return False

        # 2. Requerir que el título contenga al menos un término técnico
        if any(tech in t for tech in _TECH_ROLE_KEYWORDS):
            return True

        # 3. Si en el título no es evidente, revisar la descripción
        if description:
            d = description.lower()
            return any(tech in d for tech in _TECH_ROLE_KEYWORDS)

        return False

    @staticmethod
    def _sanitize_query(query: str) -> str:
        """Limpia la query quitando paréntesis o caracteres especiales."""
        cleaned = re.sub(r"[^\w\s-]", " ", query)
        words = [w.strip() for w in cleaned.split() if len(w.strip()) > 1]
        return " ".join(words[:3])

    @staticmethod
    def _strip_html(raw_html: str) -> str:
        """Elimina etiquetas HTML y decodifica entidades."""
        if not raw_html:
            return ""
        clean = re.sub(r"<[^>]+>", " ", raw_html)
        clean = html.unescape(clean)
        return re.sub(r"\s+", " ", clean).strip()

    def _map_remotive(self, item: dict) -> Job:
        desc = self._strip_html(item.get("description", ""))
        tags = item.get("tags") or []
        salary_str = item.get("salary", "")
        
        sal_min, sal_max = None, None
        if salary_str:
            nums = re.findall(r"\d+[\d,]*", salary_str)
            if nums:
                clean_nums = [float(n.replace(",", "")) for n in nums if float(n.replace(",", "")) > 1000]
                if len(clean_nums) >= 2:
                    sal_min, sal_max = min(clean_nums), max(clean_nums)
                elif len(clean_nums) == 1:
                    sal_min = clean_nums[0]

        return Job(
            id=f"remotive_{item.get('id', '')}",
            title=item.get("title", "Software Engineer"),
            company=item.get("company_name", "Tech Company"),
            location=item.get("candidate_required_location") or "Remote (Global)",
            is_remote=True,
            employment_type=item.get("job_type", "Full-time"),
            description=desc[:600] + ("..." if len(desc) > 600 else ""),
            apply_url=item.get("url"),
            posted_at=item.get("publication_date"),
            salary_min=sal_min,
            salary_max=sal_max,
            salary_currency="$" if "$" in salary_str else None,
            required_skills=tags[:6],
        )

    def _map_arbeitnow(self, item: dict) -> Job:
        desc = self._strip_html(item.get("description", ""))
        tags = item.get("tags") or []
        
        return Job(
            id=f"arbeitnow_{item.get('slug', '')}",
            title=item.get("title", "Developer"),
            company=item.get("company_name", "Tech Company"),
            location=item.get("location") or "Remote",
            is_remote=item.get("remote", True),
            employment_type=", ".join(item.get("job_types", [])) or "Full-time",
            description=desc[:600] + ("..." if len(desc) > 600 else ""),
            apply_url=item.get("url"),
            posted_at=str(item.get("created_at", "")),
            required_skills=tags[:6],
        )

    def _map_jsearch(self, item: dict) -> Job:
        salary = item.get("job_salary_currency")
        return Job(
            id=f"jsearch_{item.get('job_id', '')}",
            title=item.get("job_title", ""),
            company=item.get("employer_name", ""),
            location=item.get("job_location"),
            is_remote=item.get("job_is_remote", False),
            employment_type=item.get("job_employment_type"),
            description=item.get("job_description", "")[:600],
            apply_url=item.get("job_apply_link"),
            posted_at=item.get("job_posted_at_datetime_utc"),
            salary_min=item.get("job_min_salary"),
            salary_max=item.get("job_max_salary"),
            salary_currency=salary,
            required_skills=item.get("job_required_skills") or [],
        )
