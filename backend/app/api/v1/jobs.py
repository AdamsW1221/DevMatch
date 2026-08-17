"""
DevMatch — Jobs Router
Endpoints de búsqueda y matching de empleos basado en el perfil del usuario.
Soporta agregación multi-fuente y paginación para alto volumen de ofertas.
"""
import math
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_analyzer, get_evaluator, get_job_matcher, require_github_token
from app.domain.entities.job import PaginatedJobs
from app.services.evaluator import Evaluator
from app.services.github_analyzer import GithubAnalyzer
from app.services.job_matcher import JobMatcher

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.get(
    "/matches",
    summary="Empleos que encajan con tu perfil (IA Matching)",
    response_model=PaginatedJobs,
    response_description="Lista paginada de empleos ordenados por relevancia al perfil del usuario",
)
async def get_job_matches(
    current_user: Annotated[dict, Depends(require_github_token)],
    analyzer: Annotated[GithubAnalyzer, Depends(get_analyzer)],
    evaluator: Annotated[Evaluator, Depends(get_evaluator)],
    matcher: Annotated[JobMatcher, Depends(get_job_matcher)],
    location: str = Query(default="remote", description="Ubicación ('remote' o ciudad)"),
    page: int = Query(default=1, ge=1, description="Número de página"),
    page_size: int = Query(default=12, ge=1, le=50, description="Cantidad de ofertas por página"),
) -> PaginatedJobs:
    """
    Flujo completo de matching:
    1. Analiza el perfil de GitHub del usuario autenticado.
    2. Genera el score técnico y extrae lenguajes, frameworks y seniority.
    3. Busca en múltiples proveedores (RemoteOK, Remotive, Arbeitnow, Jobicy, Himalayas, Hacker News, JobSpy, JSearch).
    4. Aplica filtro estricto de seniority y tecnologías.
    5. Rankea por match_score y entrega resultados paginados.
    """
    analysis = await analyzer.analyze(
        github_token=current_user["github_token"],
        username=current_user["login"],
    )
    score = evaluator.evaluate(analysis)
    items, total = await matcher.find_matches(
        score=score,
        location=location,
        page=page,
        page_size=page_size,
    )
    total_pages = math.ceil(total / page_size) if total > 0 else 1

    return PaginatedJobs(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get(
    "/search",
    summary="Búsqueda manual de empleos (Todas las fuentes)",
    response_model=PaginatedJobs,
    response_description="Resultados de búsqueda de empleos paginados",
)
async def search_jobs(
    current_user: Annotated[dict, Depends(require_github_token)],
    matcher: Annotated[JobMatcher, Depends(get_job_matcher)],
    q: str = Query(..., description="Términos de búsqueda (ej: 'Python FastAPI remote')"),
    location: str = Query(default="remote", description="Ubicación ('remote' o ciudad)"),
    page: int = Query(default=1, ge=1, description="Número de página"),
    page_size: int = Query(default=12, ge=1, le=50, description="Cantidad de ofertas por página"),
) -> PaginatedJobs:
    """
    Búsqueda manual de empleos sin usar el perfil del usuario.
    Consulta todas las bolsas de trabajo integradas y entrega resultados paginados.
    """
    items, total = await matcher.search_manual(
        query=q,
        location=location,
        page=page,
        page_size=page_size,
    )
    total_pages = math.ceil(total / page_size) if total > 0 else 1

    return PaginatedJobs(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get(
    "/preview-queries",
    summary="Preview de queries de búsqueda",
    response_description="Queries que se usarán para buscar empleos basadas en el perfil",
)
async def preview_queries(
    current_user: Annotated[dict, Depends(require_github_token)],
    analyzer: Annotated[GithubAnalyzer, Depends(get_analyzer)],
    evaluator: Annotated[Evaluator, Depends(get_evaluator)],
) -> dict:
    """
    Muestra qué queries de búsqueda generaría el sistema sin ejecutar la búsqueda real.
    Útil para depuración y transparencia del sistema de matching.
    """
    analysis = await analyzer.analyze(
        github_token=current_user["github_token"],
        username=current_user["login"],
    )
    score = evaluator.evaluate(analysis)
    from app.services.job_matcher import JobMatcher as JM
    return {
        "search_keywords": score.search_keywords,
        "recommended_roles": score.recommended_roles,
        "seniority": score.seniority_label,
        "generated_queries": JM._build_targeted_queries(score),
    }
