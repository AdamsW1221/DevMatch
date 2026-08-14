"""
DevMatch — Profile Router
Endpoints para análisis del perfil de GitHub y scoring del desarrollador.
"""
from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import get_analyzer, get_evaluator, require_github_token
from app.domain.entities.profile_analysis import ProfileAnalysis, ProfileScore
from app.services.evaluator import Evaluator
from app.services.github_analyzer import GithubAnalyzer

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get(
    "/me",
    summary="Datos básicos del usuario autenticado",
    response_description="Username, avatar y stats de GitHub",
)
async def get_profile_me(
    current_user: Annotated[dict, Depends(require_github_token)],
    analyzer: Annotated[GithubAnalyzer, Depends(get_analyzer)],
) -> dict:
    """
    Retorna la info básica del usuario de GitHub sin ejecutar el análisis completo.
    Útil para mostrar el perfil en el dashboard sin esperar el análisis.
    """
    user = await analyzer._gh.get_user(current_user["github_token"])
    return user.model_dump(by_alias=False)


@router.get(
    "/analyze",
    summary="Análisis completo del perfil de GitHub",
    response_model=ProfileAnalysis,
    response_description="Análisis detallado: lenguajes, tecnologías, arquitectura, actividad, calidad e idioma del código",
)
async def analyze_profile(
    current_user: Annotated[dict, Depends(require_github_token)],
    analyzer: Annotated[GithubAnalyzer, Depends(get_analyzer)],
) -> ProfileAnalysis:
    """
    Dispara el análisis completo del perfil de GitHub del usuario autenticado.
    
    **Puede tardar 5-15 segundos** dependiendo del número de repositorios.
    
    Analiza:
    - Distribución de lenguajes de programación
    - Frameworks, librerías y bases de datos usadas
    - Patrones de arquitectura detectados
    - Frecuencia y consistencia de actividad (commits, contribuciones)
    - Calidad del código (tests, CI/CD, linting, naming conventions)
    - Idioma del código (inglés, español, mixto)
    """
    return await analyzer.analyze(
        github_token=current_user["github_token"],
        username=current_user["login"],
    )


@router.get(
    "/score",
    summary="Score técnico del desarrollador",
    response_model=ProfileScore,
    response_description="Score ponderado (0-100) con seniority label y roles recomendados",
)
async def get_score(
    current_user: Annotated[dict, Depends(require_github_token)],
    analyzer: Annotated[GithubAnalyzer, Depends(get_analyzer)],
    evaluator: Annotated[Evaluator, Depends(get_evaluator)],
) -> ProfileScore:
    """
    Ejecuta el análisis de perfil y retorna la evaluación técnica completa.
    
    Incluye:
    - Score global (0-100)
    - Score por dimensión (lenguajes, actividad, calidad, tecnología, arquitectura, idioma)
    - Etiqueta de seniority (Junior / Mid-Level / Senior / Lead)
    - Roles recomendados para aplicar
    - Keywords de búsqueda para job matching
    """
    analysis = await analyzer.analyze(
        github_token=current_user["github_token"],
        username=current_user["login"],
    )
    return evaluator.evaluate(analysis)
