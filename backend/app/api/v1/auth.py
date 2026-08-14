"""
DevMatch — Auth Router
Endpoints de autenticación OAuth con GitHub y gestión de tokens JWT.
"""
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from fastapi.responses import RedirectResponse

from app.api.deps import get_auth_service, get_current_user
from app.core.config import get_settings
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Auth"])
settings = get_settings()


@router.get(
    "/login",
    summary="Iniciar sesión con GitHub",
    description="Redirige al usuario a la pantalla de autorización de GitHub OAuth.",
)
def login() -> RedirectResponse:
    """Paso 1 del flujo OAuth: redirige a GitHub."""
    return RedirectResponse(url=settings.github_oauth_url)


@router.get(
    "/callback",
    summary="Callback de GitHub OAuth",
    description=(
        "GitHub redirige aquí con un `code` temporal. "
        "El backend lo intercambia por tokens JWT y redirige al frontend."
    ),
)
async def callback(
    code: Annotated[str, Query(description="Código OAuth temporal de GitHub")],
    auth: Annotated[AuthService, Depends(get_auth_service)],
) -> RedirectResponse:
    """
    Paso 2 del flujo OAuth:
    1. Canjea el code por un GitHub access token.
    2. Emite tokens JWT propios.
    3. Redirige al frontend con los tokens como query params.
    """
    result = await auth.exchange_and_authenticate(code)
    redirect_url = (
        f"{settings.frontend_success_url}"
        f"?access_token={result['access_token']}"
        f"&refresh_token={result['refresh_token']}"
    )
    return RedirectResponse(url=redirect_url)


@router.post(
    "/refresh",
    summary="Renovar access token",
    response_description="Nuevo access token JWT",
)
def refresh_token(
    body: dict,
    auth: Annotated[AuthService, Depends(get_auth_service)],
) -> dict:
    """
    Renueva el access token usando un refresh token válido.
    Body esperado: `{ "refresh_token": "..." }`
    """
    rt = body.get("refresh_token", "")
    return auth.refresh_access_token(rt)


@router.get(
    "/me",
    summary="Info del usuario autenticado",
    response_description="Payload del JWT del usuario actual",
)
def me(
    current_user: Annotated[dict, Depends(get_current_user)],
) -> dict:
    """Retorna los datos básicos del usuario extraídos del JWT."""
    return {
        "id": current_user.get("sub"),
        "login": current_user.get("login"),
        "authenticated": True,
    }


@router.post(
    "/logout",
    summary="Cerrar sesión",
    description="Instrucción al cliente de eliminar los tokens. El servidor es stateless.",
)
def logout() -> dict:
    """
    En arquitectura stateless no hay invalidación de tokens en el servidor.
    El cliente debe eliminar sus tokens localmente.
    """
    return {"message": "Sesión cerrada. Elimina tus tokens del almacenamiento local."}
