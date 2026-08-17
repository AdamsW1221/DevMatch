"""
DevMatch — Jobicy Jobs Provider
API: https://jobicy.com/api/v2/remote-jobs
Filtros: ?count=50&industry=engineering
"""
import logging
from typing import Any
import httpx

from app.domain.entities.job import Job
from app.infrastructure.jobs.helpers import strip_html, sanitize_query, is_valid_software_job

logger = logging.getLogger(__name__)


class JobicyProvider:
    URL = "https://jobicy.com/api/v2/remote-jobs"

    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client

    async def search(self, query: str = "", location: str = "remote") -> list[Job]:
        """Consulta la API pública de Jobicy."""
        clean_q = sanitize_query(query)
        params: dict[str, Any] = {
            "count": 50,
            "industry": "engineering",
        }
        if clean_q:
            params["tag"] = clean_q.split()[0].lower()

        try:
            resp = await self._client.get(self.URL, params=params, timeout=10.0)
            if resp.status_code != 200:
                logger.warning("Jobicy API returned status %s", resp.status_code)
                return []

            data = resp.json().get("jobs", [])
            jobs: list[Job] = []
            clean_terms = [t.lower() for t in clean_q.split() if len(t) > 1]

            for item in data:
                title = item.get("jobTitle", "Software Engineer")
                desc = strip_html(item.get("jobDescription", "") or item.get("jobExcerpt", ""))
                
                text_corpus = f"{title} {desc[:300]}".lower()
                if clean_terms and not any(term in text_corpus for term in clean_terms):
                    continue

                if not is_valid_software_job(title, desc):
                    continue

                sal_min = None
                sal_max = None
                try:
                    if item.get("annualSalaryMin"):
                        sal_min = float(item.get("annualSalaryMin"))
                    if item.get("annualSalaryMax"):
                        sal_max = float(item.get("annualSalaryMax"))
                except (ValueError, TypeError):
                    pass

                job_types = item.get("jobType")
                if isinstance(job_types, list):
                    emp_type = ", ".join(job_types)
                else:
                    emp_type = str(job_types or "Full-time")

                job_id = str(item.get("id") or hash(f"{title}_{item.get('companyName')}"))
                jobs.append(
                    Job(
                        id=f"jobicy_{job_id}",
                        title=title,
                        company=item.get("companyName", "Tech Employer"),
                        location=item.get("jobGeo") or "Remote (Anywhere)",
                        is_remote=True,
                        employment_type=emp_type,
                        description=desc[:500] + ("..." if len(desc) > 500 else ""),
                        apply_url=item.get("url"),
                        posted_at=item.get("pubDate"),
                        salary_min=sal_min,
                        salary_max=sal_max,
                        salary_currency=item.get("salaryCurrency") or ("USD" if (sal_min or sal_max) else None),
                        required_skills=item.get("jobIndustry") if isinstance(item.get("jobIndustry"), list) else [],
                        source="Jobicy",
                    )
                )

                if len(jobs) >= 25:
                    break

            return jobs

        except Exception as exc:
            logger.warning("Jobicy provider search failed: %s", exc)
            return []
