"""
DevMatch — LinkedIn Public Guest Jobs Provider
Usa el endpoint público de búsqueda de LinkedIn sin requerir login o API key.
Soporta filtros de keywords, ubicación y modalidad remota con caché en memoria.
"""
import logging
import time
from typing import Any
import httpx
from bs4 import BeautifulSoup

from app.domain.entities.job import Job
from app.infrastructure.jobs.helpers import is_valid_software_job, sanitize_query

logger = logging.getLogger(__name__)


class LinkedInProvider:
    URL = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"

    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client
        self._cache: dict[str, tuple[float, list[Job]]] = {}

    async def search(self, query: str = "", location: str = "remote") -> list[Job]:
        """Consulta el endpoint público de ofertas de empleo de LinkedIn."""
        clean_q = sanitize_query(query)
        if not clean_q:
            clean_q = "software developer"

        cache_key = f"{clean_q.lower()}_{location.lower()}"
        now = time.time()
        if cache_key in self._cache:
            ts, cached_jobs = self._cache[cache_key]
            if now - ts < 300:  # 5 min TTL
                return cached_jobs

        is_remote = location.lower() == "remote"
        params: dict[str, Any] = {
            "keywords": clean_q,
            "location": "Worldwide" if is_remote else location,
            "f_TPR": "r2592000",  # Publicadas en el último mes
            "start": 0,
        }
        if is_remote:
            params["f_WT"] = "2"  # Filtro de remoto en LinkedIn

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9,es;q=0.8",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }

        try:
            resp = await self._client.get(self.URL, params=params, headers=headers, timeout=8.0)
            if resp.status_code != 200:
                logger.debug("LinkedIn public jobs returned status %s", resp.status_code)
                return []

            soup = BeautifulSoup(resp.text, "html.parser")
            cards = soup.find_all("li")
            jobs: list[Job] = []

            for card in cards:
                title_elem = card.find("h3", class_="base-search-card__title")
                comp_elem = card.find("h4", class_="base-search-card__subtitle") or card.find("a", class_="hidden-nested-link")
                loc_elem = card.find("span", class_="job-search-card__location")
                date_elem = card.find("time", class_="job-search-card__listdate") or card.find("time")
                link_elem = card.find("a", class_="base-card__full-link") or card.find("a")

                if not title_elem or not comp_elem:
                    continue

                title = title_elem.text.strip()
                company = comp_elem.text.strip()
                loc_text = loc_elem.text.strip() if loc_elem else ("Remote" if is_remote else "")
                posted_text = date_elem.text.strip() if date_elem else None
                apply_url = link_elem.get("href") if link_elem else None

                if not is_valid_software_job(title):
                    continue

                job_id = abs(hash(f"{title}_{company}_{apply_url}"))

                jobs.append(
                    Job(
                        id=f"linkedin_{job_id}",
                        title=title,
                        company=company,
                        location=loc_text or "Remote",
                        is_remote=is_remote,
                        employment_type="Full-time",
                        description=f"Oferta de desarrollo publicada en LinkedIn para {title} en {company}. Ubicación: {loc_text}.",
                        apply_url=apply_url,
                        posted_at=posted_text,
                        salary_min=None,
                        salary_max=None,
                        salary_currency=None,
                        required_skills=[w for w in ["Python", "React", "JavaScript", "TypeScript", "Node", "FastAPI", "Django"] if w.lower() in title.lower()],
                        source="LinkedIn",
                    )
                )

                if len(jobs) >= 20:
                    break

            if jobs:
                self._cache[cache_key] = (now, jobs)

            return jobs

        except Exception as exc:
            logger.debug("LinkedIn provider search exception: %s", exc)
            return []
