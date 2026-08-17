"""
DevMatch — Hacker News (Algolia) Jobs Provider
API: https://hn.algolia.com/api/v1/search_by_date
Filtros: query=who is hiring {query}&tags=comment
"""
import logging
import re
from typing import Any
import httpx

from app.domain.entities.job import Job
from app.infrastructure.jobs.helpers import strip_html, sanitize_query, is_valid_software_job, parse_salary_range

logger = logging.getLogger(__name__)


class HackerNewsProvider:
    URL = "https://hn.algolia.com/api/v1/search_by_date"

    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client

    async def search(self, query: str = "", location: str = "remote") -> list[Job]:
        """Busca comentarios de ofertas en Hacker News 'Who is hiring?'."""
        clean_q = sanitize_query(query)
        search_query = f"who is hiring {clean_q}".strip()

        params: dict[str, Any] = {
            "query": search_query,
            "tags": "comment",
            "hitsPerPage": 30,
        }

        try:
            resp = await self._client.get(self.URL, params=params, timeout=10.0)
            if resp.status_code != 200:
                logger.warning("Hacker News Algolia API returned status %s", resp.status_code)
                return []

            data = resp.json().get("hits", [])
            jobs: list[Job] = []

            for item in data:
                raw_text = item.get("comment_text") or ""
                if not raw_text or len(raw_text) < 60:
                    continue

                clean_text = strip_html(raw_text)
                first_line = clean_text.split("\n")[0].strip()
                
                # Descartar comentarios informales o que no contengan pipes / keywords de hiring
                if "|" not in first_line and not any(k in first_line.lower() for k in ["hiring", "looking for", "seeking", "engineer", "developer"]):
                    continue

                parts = [p.strip() for p in first_line.split("|") if p.strip()]

                # Formato HN: Company | Role | Location | Remote/Onsite | Tech Stack
                if len(parts) >= 2:
                    company = parts[0]
                    title = parts[1]
                else:
                    continue

                if not is_valid_software_job(title, clean_text):
                    continue

                # Extraer URL si existe en el texto
                urls = re.findall(r"https?://[^\s<>\"']+", raw_text)
                apply_url = urls[0] if urls else f"https://news.ycombinator.com/item?id={item.get('objectID')}"

                # Detección de remoto
                is_remote = "remote" in clean_text.lower() or "remote" in first_line.lower()
                loc = parts[2] if len(parts) >= 3 else ("Remote" if is_remote else "Worldwide")

                sal_min, sal_max, cur = parse_salary_range(clean_text)

                jobs.append(
                    Job(
                        id=f"hn_{item.get('objectID')}",
                        title=title,
                        company=company,
                        location=loc,
                        is_remote=is_remote,
                        employment_type="Full-time",
                        description=clean_text[:500] + ("..." if len(clean_text) > 500 else ""),
                        apply_url=apply_url,
                        posted_at=item.get("created_at"),
                        salary_min=sal_min,
                        salary_max=sal_max,
                        salary_currency=cur,
                        required_skills=[w for w in ["Python", "React", "TypeScript", "Node", "Go", "Rust", "FastAPI", "Django"] if w.lower() in clean_text.lower()],
                        source="Hacker News",
                    )
                )

                if len(jobs) >= 20:
                    break

            return jobs

        except Exception as exc:
            logger.warning("Hacker News provider search failed: %s", exc)
            return []
