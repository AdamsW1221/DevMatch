"""
DevMatch — JobSpy Provider (LinkedIn, Indeed, Glassdoor, ZipRecruiter)
Usa el paquete python-jobspy si está instalado en el entorno.
Ejecuta el scraping en un thread pool asíncrono con timeout protector.
"""
import asyncio
import logging
from typing import Any

from app.domain.entities.job import Job
from app.infrastructure.jobs.helpers import is_valid_software_job, sanitize_query

logger = logging.getLogger(__name__)


class JobSpyProvider:
    def __init__(self) -> None:
        self._is_available = self._check_availability()

    @staticmethod
    def _check_availability() -> bool:
        try:
            import jobspy  # noqa: F401
            return True
        except ImportError:
            logger.info("python-jobspy not installed; JobSpy provider will be disabled.")
            return False

    async def search(self, query: str = "", location: str = "remote") -> list[Job]:
        """Ejecuta búsqueda a través del motor JobSpy."""
        if not self._is_available:
            return []

        clean_q = sanitize_query(query)
        if not clean_q:
            clean_q = "software developer"

        # Ejecutar en thread asíncrono con timeout protector de 4 segundos
        try:
            return await asyncio.wait_for(
                asyncio.to_thread(self._scrape_sync, clean_q, location),
                timeout=4.0,
            )
        except asyncio.TimeoutError:
            logger.debug("JobSpy scraper reached timeout limit for '%s'", query)
            return []
        except Exception as exc:
            logger.warning("JobSpy scraper failed for '%s': %s", query, exc)
            return []

    def _scrape_sync(self, search_term: str, location: str) -> list[Job]:
        """Llamada síncrona a python-jobspy."""
        try:
            from jobspy import scrape_jobs

            sites = ["indeed", "linkedin", "zip_recruiter"]
            df = scrape_jobs(
                site_name=sites,
                search_term=search_term,
                location=location,
                results_wanted=10,
                country_indeed="usa",
                is_remote=(location.lower() == "remote"),
            )

            if df is None or df.empty:
                return []

            jobs: list[Job] = []
            for _, row in df.iterrows():
                title = str(row.get("title") or "")
                desc = str(row.get("description") or "")
                if not is_valid_software_job(title, desc):
                    continue

                sal_min = row.get("min_amount")
                sal_max = row.get("max_amount")
                currency = row.get("currency")

                site_source = str(row.get("site") or "JobSpy").capitalize()
                job_id = str(row.get("id") or hash(f"{title}_{row.get('company')}"))

                jobs.append(
                    Job(
                        id=f"jobspy_{site_source.lower()}_{job_id}",
                        title=title,
                        company=str(row.get("company") or "Tech Company"),
                        location=str(row.get("location") or "Remote"),
                        is_remote=bool(row.get("is_remote", True)),
                        employment_type=str(row.get("job_type") or "Full-time"),
                        description=desc[:500] + ("..." if len(desc) > 500 else ""),
                        apply_url=str(row.get("job_url") or ""),
                        posted_at=str(row.get("date_posted") or ""),
                        salary_min=float(sal_min) if sal_min is not None else None,
                        salary_max=float(sal_max) if sal_max is not None else None,
                        salary_currency=str(currency) if currency else "USD",
                        required_skills=[],
                        source=f"JobSpy ({site_source})",
                    )
                )

            return jobs

        except Exception as exc:
            logger.warning("JobSpy sync scrape error: %s", exc)
            return []
