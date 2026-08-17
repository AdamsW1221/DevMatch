"""
DevMatch — Himalayas Jobs Provider
API: https://himalayas.app/jobs/api
Filtros: ?limit=50&offset=0
"""
import datetime
import logging
from typing import Any
import httpx

from app.domain.entities.job import Job
from app.infrastructure.jobs.helpers import strip_html, sanitize_query, is_valid_software_job

logger = logging.getLogger(__name__)


class HimalayasProvider:
    URL = "https://himalayas.app/jobs/api"

    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client

    async def search(self, query: str = "", location: str = "remote") -> list[Job]:
        """Consulta la API pública de Himalayas."""
        clean_q = sanitize_query(query)
        params: dict[str, Any] = {
            "limit": 50,
            "offset": 0,
        }

        try:
            resp = await self._client.get(self.URL, params=params, timeout=10.0)
            if resp.status_code != 200:
                logger.warning("Himalayas API returned status %s", resp.status_code)
                return []

            data = resp.json().get("jobs", [])
            jobs: list[Job] = []
            clean_terms = [t.lower() for t in clean_q.split() if len(t) > 1]

            for item in data:
                title = item.get("title", "Software Engineer")
                desc = strip_html(item.get("description", "") or item.get("excerpt", ""))
                cats = item.get("categories") or []
                parent_cats = item.get("parentCategories") or []
                raw_cats = [c if isinstance(c, str) else str(c) for c in (cats + parent_cats)]
                all_cats = [c.replace("-", " ") for c in raw_cats]

                text_corpus = f"{title} {' '.join(all_cats)} {desc[:600]}".lower()
                if clean_terms and not any(term in text_corpus for term in clean_terms):
                    continue

                if not is_valid_software_job(title, desc):
                    continue

                sal_min = None
                sal_max = None
                try:
                    if item.get("minSalary"):
                        sal_min = float(item.get("minSalary"))
                    if item.get("maxSalary"):
                        sal_max = float(item.get("maxSalary"))
                except (ValueError, TypeError):
                    pass

                job_id = str(item.get("guid") or item.get("companySlug") or hash(f"{title}_{item.get('companyName')}"))
                locs = item.get("locationRestrictions") or []
                loc_str = ", ".join(locs) if locs else "Remote (Worldwide)"

                pub_raw = item.get("pubDate")
                posted_str = None
                if pub_raw:
                    try:
                        posted_str = datetime.datetime.fromtimestamp(int(pub_raw), tz=datetime.timezone.utc).isoformat()
                    except Exception:
                        posted_str = str(pub_raw)

                jobs.append(
                    Job(
                        id=f"himalayas_{job_id}",
                        title=title,
                        company=item.get("companyName", "Tech Employer"),
                        location=loc_str,
                        is_remote=True,
                        employment_type=item.get("employmentType") or "Full-time",
                        description=desc[:500] + ("..." if len(desc) > 500 else ""),
                        apply_url=item.get("applicationLink"),
                        posted_at=posted_str,
                        salary_min=sal_min,
                        salary_max=sal_max,
                        salary_currency=item.get("currency") or ("USD" if (sal_min or sal_max) else None),
                        required_skills=all_cats[:6],
                        source="Himalayas",
                    )
                )

                if len(jobs) >= 25:
                    break

            return jobs

        except Exception as exc:
            logger.warning("Himalayas provider search failed: %s", exc)
            return []
