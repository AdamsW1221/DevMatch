"""
DevMatch — JSearch Client (Adaptador)
Implementa JobsPort usando la API de JSearch en RapidAPI.
Agrega LinkedIn, Indeed, Glassdoor y más.
"""
import logging

import httpx

from app.core.config import get_settings
from app.core.exceptions import ExternalServiceException
from app.domain.entities.job import Job
from app.domain.interfaces.jobs_port import JobsPort

logger = logging.getLogger(__name__)
settings = get_settings()


class JSearchClient(JobsPort):
    """Adaptador concreto para la API JSearch (RapidAPI)."""

    _BASE_URL = "https://jsearch.p.rapidapi.com/search"

    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self._client = client or httpx.AsyncClient(timeout=15.0)

    @property
    def _headers(self) -> dict[str, str]:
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
        try:
            resp = await self._client.get(
                self._BASE_URL,
                headers=self._headers,
                params={
                    "query": query,
                    "location": location,
                    "num_pages": str(num_pages),
                    "date_posted": "month",
                    "remote_jobs_only": "true" if location == "remote" else "false",
                },
            )
            resp.raise_for_status()
            raw = resp.json().get("data", [])
            return [self._map(item) for item in raw]
        except httpx.HTTPStatusError as exc:
            logger.error("JSearch HTTP error: %s", exc.response.status_code)
            raise ExternalServiceException("JSearch", str(exc)) from exc
        except httpx.RequestError as exc:
            raise ExternalServiceException("JSearch", str(exc)) from exc

    @staticmethod
    def _map(item: dict) -> Job:
        """Mapea la respuesta cruda de JSearch a la entidad Job."""
        salary = item.get("job_salary_currency")
        return Job(
            id=item.get("job_id", ""),
            title=item.get("job_title", ""),
            company=item.get("employer_name", ""),
            location=item.get("job_location"),
            is_remote=item.get("job_is_remote", False),
            employment_type=item.get("job_employment_type"),
            description=item.get("job_description", "")[:1000],
            apply_url=item.get("job_apply_link"),
            posted_at=item.get("job_posted_at_datetime_utc"),
            salary_min=item.get("job_min_salary"),
            salary_max=item.get("job_max_salary"),
            salary_currency=salary,
            required_skills=item.get("job_required_skills") or [],
        )
