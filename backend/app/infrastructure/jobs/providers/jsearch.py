"""
DevMatch — RapidAPI JSearch Provider
API: https://jsearch.p.rapidapi.com/search
"""
import logging
import httpx

from app.core.config import get_settings
from app.domain.entities.job import Job
from app.infrastructure.jobs.helpers import is_valid_software_job

logger = logging.getLogger(__name__)
settings = get_settings()


class JSearchProvider:
    URL = "https://jsearch.p.rapidapi.com/search"

    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client

    @property
    def headers(self) -> dict[str, str]:
        return {
            "X-RapidAPI-Key": settings.rapidapi_key,
            "X-RapidAPI-Host": settings.rapidapi_host,
        }

    async def search(self, query: str = "", location: str = "remote", num_pages: int = 1) -> list[Job]:
        """Consulta RapidAPI JSearch si la API Key está configurada."""
        if not settings.rapidapi_key:
            return []

        try:
            resp = await self._client.get(
                self.URL,
                headers=self.headers,
                params={
                    "query": f"{query} developer {location}".strip(),
                    "num_pages": str(num_pages),
                    "date_posted": "month",
                },
                timeout=12.0,
            )
            if resp.status_code != 200:
                logger.warning("JSearch API returned status %s", resp.status_code)
                return []

            raw = resp.json().get("data", [])
            jobs: list[Job] = []

            for item in raw:
                title = item.get("job_title", "")
                desc = item.get("job_description", "")
                if not is_valid_software_job(title, desc):
                    continue

                sal_min = None
                sal_max = None
                try:
                    if item.get("job_min_salary"):
                        sal_min = float(item.get("job_min_salary"))
                    if item.get("job_max_salary"):
                        sal_max = float(item.get("job_max_salary"))
                except (ValueError, TypeError):
                    pass

                jobs.append(
                    Job(
                        id=f"jsearch_{item.get('job_id', '')}",
                        title=title,
                        company=item.get("employer_name", "Company"),
                        location=item.get("job_location") or ("Remote" if item.get("job_is_remote") else "Worldwide"),
                        is_remote=item.get("job_is_remote", False),
                        employment_type=item.get("job_employment_type"),
                        description=desc[:500] + ("..." if len(desc) > 500 else ""),
                        apply_url=item.get("job_apply_link"),
                        posted_at=item.get("job_posted_at_datetime_utc"),
                        salary_min=sal_min,
                        salary_max=sal_max,
                        salary_currency=item.get("job_salary_currency"),
                        required_skills=item.get("job_required_skills") or [],
                        source="RapidAPI (JSearch)",
                    )
                )

            return jobs

        except Exception as exc:
            logger.warning("JSearch provider search failed: %s", exc)
            return []
