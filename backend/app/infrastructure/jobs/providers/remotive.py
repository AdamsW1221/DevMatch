"""
DevMatch — Remotive Jobs Provider
API: https://remotive.com/api/remote-jobs
Filtros: ?category=software-dev&search=...
"""
import logging
from typing import Any
import httpx

from app.domain.entities.job import Job
from app.infrastructure.jobs.helpers import strip_html, sanitize_query, is_valid_software_job, parse_salary_range

logger = logging.getLogger(__name__)


class RemotiveProvider:
    URL = "https://remotive.com/api/remote-jobs"

    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client

    async def search(self, query: str = "", location: str = "remote") -> list[Job]:
        """Busca en Remotive filtrando por la categoría software-dev."""
        clean_q = sanitize_query(query)
        params: dict[str, Any] = {
            "category": "software-dev",
            "limit": 30,
        }
        if clean_q:
            params["search"] = clean_q

        try:
            resp = await self._client.get(self.URL, params=params, timeout=10.0)
            if resp.status_code != 200:
                logger.warning("Remotive API returned status %s", resp.status_code)
                return []

            data = resp.json().get("jobs", [])
            jobs: list[Job] = []

            for item in data:
                title = item.get("title", "Software Engineer")
                desc = strip_html(item.get("description", ""))
                
                if not is_valid_software_job(title, desc):
                    continue

                tags = item.get("tags") or []
                salary_str = item.get("salary", "")
                sal_min, sal_max, cur = parse_salary_range(salary_str)

                job_id = str(item.get("id", ""))
                jobs.append(
                    Job(
                        id=f"remotive_{job_id}",
                        title=title,
                        company=item.get("company_name", "Tech Company"),
                        location=item.get("candidate_required_location") or "Remote (Global)",
                        is_remote=True,
                        employment_type=item.get("job_type", "Full-time"),
                        description=desc[:500] + ("..." if len(desc) > 500 else ""),
                        apply_url=item.get("url"),
                        posted_at=item.get("publication_date"),
                        salary_min=sal_min,
                        salary_max=sal_max,
                        salary_currency=cur or ("USD" if (sal_min or sal_max) else None),
                        required_skills=tags[:6],
                        source="Remotive",
                    )
                )

            return jobs

        except Exception as exc:
            logger.warning("Remotive provider search failed: %s", exc)
            return []
