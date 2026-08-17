"""
DevMatch — Multi-Source Aggregated Jobs Client (Adaptador Principal)
Implementa JobsPort consultando en paralelo todas las fuentes configuradas:
RemoteOK, Remotive, Arbeitnow, Jobicy, Himalayas, Hacker News, JobSpy y RapidAPI.
"""
import asyncio
import logging
from typing import Any
import httpx

from app.domain.entities.job import Job
from app.domain.interfaces.jobs_port import JobsPort
from app.infrastructure.jobs.helpers import is_valid_software_job
from app.infrastructure.jobs.providers import (
    ArbeitnowProvider,
    HackerNewsProvider,
    HimalayasProvider,
    JobicyProvider,
    JobSpyProvider,
    JSearchProvider,
    LinkedInProvider,
    RemoteOKProvider,
    RemotiveProvider,
)

logger = logging.getLogger(__name__)


class AggregatedJobsClient(JobsPort):
    """
    Cliente multi-fuente que agrega ofertas de trabajo de desarrollo en tiempo real
    con ejecución concurrente y deduplicación.
    """

    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self._client = client or httpx.AsyncClient(timeout=15.0)
        self._remoteok = RemoteOKProvider(self._client)
        self._remotive = RemotiveProvider(self._client)
        self._arbeitnow = ArbeitnowProvider(self._client)
        self._jobicy = JobicyProvider(self._client)
        self._himalayas = HimalayasProvider(self._client)
        self._hackernews = HackerNewsProvider(self._client)
        self._linkedin = LinkedInProvider(self._client)
        self._jsearch = JSearchProvider(self._client)
        self._jobspy = JobSpyProvider()

    async def search(
        self,
        query: str,
        location: str = "remote",
        num_pages: int = 1,
    ) -> list[Job]:
        """
        Ejecuta la búsqueda concurrente en todos los proveedores disponibles.
        """
        tasks = [
            self._remoteok.search(query, location),
            self._remotive.search(query, location),
            self._arbeitnow.search(query, location),
            self._jobicy.search(query, location),
            self._himalayas.search(query, location),
            self._hackernews.search(query, location),
            self._linkedin.search(query, location),
            self._jobspy.search(query, location),
            self._jsearch.search(query, location, num_pages),
        ]

        results = await asyncio.gather(*tasks, return_exceptions=True)
        all_jobs: list[Job] = []

        for res in results:
            if isinstance(res, list):
                all_jobs.extend(res)
            elif isinstance(res, Exception):
                logger.warning("Error fetching jobs from provider: %s", res)

        # Deduplicación y validación estricta
        unique_jobs: list[Job] = []
        seen: set[str] = set()

        for j in all_jobs:
            if not is_valid_software_job(j.title, j.description):
                continue

            # Clave de deduplicación basada en título y empresa
            norm_title = "".join(ch for ch in j.title.lower() if ch.isalnum())
            norm_comp = "".join(ch for ch in j.company.lower() if ch.isalnum())
            key = f"{norm_title}_{norm_comp}"

            if key not in seen:
                seen.add(key)
                unique_jobs.append(j)

        logger.info(
            "Aggregated %s total unique jobs for query='%s' (from %s raw results)",
            len(unique_jobs),
            query,
            len(all_jobs),
        )
        return unique_jobs
