"""
DevMatch — Jobs Router
Endpoints de búsqueda y matching de empleos basado en el perfil del usuario.
"""
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_analyzer, get_evaluator, get_job_matcher, require_github_token
from app.domain.entities.job import Job
from app.domain.entities.profile_analysis import ProfileScore
from app.services.evaluator import Evaluator
from app.services.github_analyzer import GithubAnalyzer
from app.services.job_matcher import JobMatcher

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.get(
    "/matches",
    summary="Empleos que encajan con tu perfil",
    response_model=list[Job],
    response_description="Lista de empleos ordenados por relevancia al perfil del usuario",
)
async def get_job_matches(
    current_user: Annotated[dict, Depends(require_github_token)],
    analyzer: Annotated[GithubAnalyzer, Depends(get_analyzer)],
    evaluator: Annotated[Evaluator, Depends(get_evaluator)],
    matcher: Annotated[JobMatcher, Depends(get_job_matcher)],
    location: str = Query(default="remote", description="Ubicación ('remote' o ciudad)"),
    max_results: int = Query(default=20, ge=1, le=50, description="Número máximo de resultados"),
) -> list[Job]:
    """
    Flujo completo de matching:
    1. Analiza el perfil de GitHub del usuario autenticado.
    2. Genera el score técnico.
    3. Busca empleos que encajen con las tecnologías y roles detectados.
    4. Rankea los resultados por relevancia.
    
    **Puede tardar 15-30 segundos** (incluye análisis + búsqueda).
    """
    analysis = await analyzer.analyze(
        github_token=current_user["github_token"],
        username=current_user["login"],
    )
    score = evaluator.evaluate(analysis)
    return await matcher.find_matches(
        score=score,
        location=location,
        max_results=max_results,
    )


@router.get(
    "/search",
    summary="Búsqueda manual de empleos",
    response_model=list[Job],
    response_description="Resultados de búsqueda de empleos",
)
async def search_jobs(
    current_user: Annotated[dict, Depends(require_github_token)],
    matcher: Annotated[JobMatcher, Depends(get_job_matcher)],
    q: str = Query(..., description="Términos de búsqueda (ej: 'Python FastAPI remote')"),
    location: str = Query(default="remote", description="Ubicación ('remote' o ciudad)"),
) -> list[Job]:
    """
    Búsqueda manual de empleos sin usar el perfil del usuario.
    Útil para explorar oportunidades con keywords personalizadas.
    """
    return await matcher.search_manual(query=q, location=location)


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
        "generated_queries": JM._build_queries(score),
    }
