"""
DevMatch — RemoteOK Jobs Provider
API: https://remoteok.com/api
Filtros: ?tag=python, ?tag=react, etc.
"""
import logging
from typing import Any
import httpx

from app.domain.entities.job import Job
from app.infrastructure.jobs.helpers import strip_html, sanitize_query, is_valid_software_job

logger = logging.getLogger(__name__)


class RemoteOKProvider:
    URL = "https://remoteok.com/api"

    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client

    async def search(self, query: str = "", location: str = "remote") -> list[Job]:
        """Consulta la API pública de RemoteOK."""
        clean_q = sanitize_query(query)
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 DevMatch/1.0",
            "Accept": "application/json",
        }

        params: dict[str, Any] = {}
        if clean_q:
            # RemoteOK admite tags en query param o subruta
            tag = clean_q.split()[0].lower()
            params["tag"] = tag

        try:
            resp = await self._client.get(self.URL, params=params, headers=headers, timeout=10.0)
            if resp.status_code != 200:
                logger.warning("RemoteOK returned status %s", resp.status_code)
                return []

            data = resp.json()
            if not isinstance(data, list):
                return []

            jobs: list[Job] = []
            clean_terms = [t.lower() for t in clean_q.split() if len(t) > 1]

            for item in data:
                if not isinstance(item, dict) or "position" not in item:
                    continue  # Ignorar disclaimer legal inicial

                title = item.get("position", "")
                desc = strip_html(item.get("description", ""))
                tags = item.get("tags") or []
                
                # Filtrar si hay query y no coincide con título, tags o descripción
                text_corpus = f"{title} {' '.join(tags)} {desc[:300]}".lower()
                if clean_terms and not any(term in text_corpus for term in clean_terms):
                    continue

                if not is_valid_software_job(title, desc):
                    continue

                sal_min = item.get("salary_min")
                sal_max = item.get("salary_max")
                if sal_min is not None:
                    try:
                        sal_min = float(sal_min)
                    except (ValueError, TypeError):
                        sal_min = None
                if sal_max is not None:
                    try:
                        sal_max = float(sal_max)
                    except (ValueError, TypeError):
                        sal_max = None

                job_id = str(item.get("id") or item.get("slug") or hash(f"{title}_{item.get('company')}"))
                apply_url = item.get("apply_url") or item.get("url")
                if apply_url and apply_url.startswith("/"):
                    apply_url = f"https://remoteok.com{apply_url}"

                jobs.append(
                    Job(
                        id=f"remoteok_{job_id}",
                        title=title,
                        company=item.get("company", "Remote Tech"),
                        location=item.get("location") or "Remote (Global)",
                        is_remote=True,
                        employment_type="Full-time",
                        description=desc[:500] + ("..." if len(desc) > 500 else ""),
                        apply_url=apply_url,
                        posted_at=str(item.get("date") or ""),
                        salary_min=sal_min,
                        salary_max=sal_max,
                        salary_currency="USD" if (sal_min or sal_max) else None,
                        required_skills=tags[:6],
                        source="RemoteOK",
                    )
                )

                if len(jobs) >= 30:
                    break

            return jobs

        except Exception as exc:
            logger.warning("RemoteOK provider search failed: %s", exc)
            return []
