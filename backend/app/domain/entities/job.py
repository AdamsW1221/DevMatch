"""DevMatch — Domain Entity: Job"""
from pydantic import BaseModel, HttpUrl


class Job(BaseModel):
    """Oferta de trabajo extraída de JSearch."""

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
