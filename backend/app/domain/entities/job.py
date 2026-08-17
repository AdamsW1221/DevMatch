"""DevMatch — Domain Entity: Job"""
from pydantic import BaseModel, HttpUrl


class Job(BaseModel):
    """Oferta de trabajo unificada de múltiples fuentes."""

    id: str
    title: str
    company: str
    location: str | None = None
    is_remote: bool = False
    employment_type: str | None = None
    description: str | None = None
    apply_url: str | None = None
    posted_at: str | None = None
    salary_min: float | None = None
    salary_max: float | None = None
    salary_currency: str | None = None
    required_skills: list[str] = []
    match_score: float | None = None
    source: str | None = None


class PaginatedJobs(BaseModel):
    """Respuesta paginada para listas de ofertas de trabajo."""
    items: list[Job]
    total: int
    page: int
    page_size: int
    total_pages: int

