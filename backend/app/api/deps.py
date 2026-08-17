"""
DevMatch — Dependencias Inyectables (FastAPI)
Define los depends reutilizables: autenticación, servicios, clientes.
"""
from functools import lru_cache
from typing import Annotated

import httpx
from fastapi import Depends, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.exceptions import UnauthorizedException
from app.core.security import decode_token
from app.infrastructure.github.github_client import GithubClient
from app.infrastructure.jobs.aggregated_jobs_client import AggregatedJobsClient
from app.services.auth_service import AuthService
from app.services.evaluator import Evaluator
from app.services.github_analyzer import GithubAnalyzer
from app.services.job_matcher import JobMatcher

_bearer = HTTPBearer(auto_error=False)


# ── Shared HTTP Client (un pool por aplicación) ──────────────────────────────
@lru_cache(maxsize=1)
def get_http_client() -> httpx.AsyncClient:
    return httpx.AsyncClient(timeout=25.0)


# ── Infraestructura ──────────────────────────────────────────────────────────

def get_github_client() -> GithubClient:
    return GithubClient(client=get_http_client())


def get_jobs_client() -> AggregatedJobsClient:
    return AggregatedJobsClient(client=get_http_client())


# ── Servicios ────────────────────────────────────────────────────────────────

def get_auth_service(
    gh: Annotated[GithubClient, Depends(get_github_client)],
) -> AuthService:
    return AuthService(github=gh)


def get_analyzer(
    gh: Annotated[GithubClient, Depends(get_github_client)],
) -> GithubAnalyzer:
    return GithubAnalyzer(client=gh)


def get_evaluator() -> Evaluator:
    return Evaluator()


def get_job_matcher(
    jobs: Annotated[AggregatedJobsClient, Depends(get_jobs_client)],
) -> JobMatcher:
    return JobMatcher(jobs_client=jobs)


# ── Autenticación ────────────────────────────────────────────────────────────

def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Security(_bearer)],
) -> dict:
    """
    Extrae y valida el JWT del header Authorization: Bearer <token>.
    Retorna el payload del token (sub, login, github_token).
    """
    if not credentials:
        raise UnauthorizedException("Token de autenticación requerido.")
    return decode_token(credentials.credentials, expected_type="access")


def require_github_token(
    current_user: Annotated[dict, Depends(get_current_user)],
) -> dict:
    """
    Asegura que el token JWT contenga el github_token.
    Si el usuario renovó via refresh token, pedirá re-autenticación.
    """
    if not current_user.get("github_token"):
        raise UnauthorizedException(
            "Sesión de GitHub expirada. Por favor, vuelve a iniciar sesión."
        )
    return current_user
