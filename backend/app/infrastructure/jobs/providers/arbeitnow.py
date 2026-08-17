"""
DevMatch — Arbeitnow Jobs Provider
API: https://www.arbeitnow.com/api/job-board-api
Filtros: ?page=1
"""
import logging
import httpx

from app.domain.entities.job import Job
from app.infrastructure.jobs.helpers import strip_html, sanitize_query, is_valid_software_job

logger = logging.getLogger(__name__)


class ArbeitnowProvider:
    URL = "https://www.arbeitnow.com/api/job-board-api"

    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client

    async def search(self, query: str = "", location: str = "remote") -> list[Job]:
        """Busca en Arbeitnow y filtra por coincidencia de términos de software."""
        clean_q = sanitize_query(query)
        clean_terms = [t.lower() for t in clean_q.split() if len(t) > 1]

        try:
            resp = await self._client.get(self.URL, params={"page": 1}, timeout=10.0)
            if resp.status_code != 200:
                logger.warning("Arbeitnow API returned status %s", resp.status_code)
                return []

            data = resp.json().get("data", [])
            jobs: list[Job] = []

            for item in data:
                title = item.get("title", "Developer")
                desc = strip_html(item.get("description", ""))
                tags = item.get("tags") or []

                text_corpus = f"{title} {' '.join(tags)} {desc[:300]}".lower()
                if clean_terms and not any(term in text_corpus for term in clean_terms):
                    continue

                if not is_valid_software_job(title, desc):
                    continue

                slug = item.get("slug") or hash(f"{title}_{item.get('company_name')}")
                jobs.append(
                    Job(
                        id=f"arbeitnow_{slug}",
                        title=title,
                        company=item.get("company_name", "Tech Company"),
                        location=item.get("location") or "Remote",
                        is_remote=item.get("remote", True),
                        employment_type=", ".join(item.get("job_types", [])) or "Full-time",
                        description=desc[:500] + ("..." if len(desc) > 500 else ""),
                        apply_url=item.get("url"),
                        posted_at=str(item.get("created_at", "")),
                        required_skills=tags[:6],
                        source="Arbeitnow",
                    )
                )

                if len(jobs) >= 25:
                    break

            return jobs

        except Exception as exc:
            logger.warning("Arbeitnow provider search failed: %s", exc)
            return []
