"""
DevMatch — Auth Service (Caso de Uso)
Orquesta el flujo de autenticación OAuth con GitHub y emisión de tokens JWT.
"""
import logging

from app.core.config import get_settings
from app.core.security import create_access_token, create_refresh_token, decode_token
from app.domain.entities.user import GithubUser
from app.infrastructure.github.github_client import GithubClient

logger = logging.getLogger(__name__)
settings = get_settings()


class AuthService:
    """Caso de uso de autenticación: OAuth → JWT."""

    def __init__(self, github: GithubClient) -> None:
        self._github = github

    async def exchange_and_authenticate(self, code: str) -> dict:
        """
        Flujo completo:
        1. Canjea el OAuth code de GitHub por un GitHub access token.
        2. Obtiene los datos del usuario con ese token.
        3. Emite un par access/refresh JWT propio.

        Retorna dict con tokens y datos básicos del usuario.
        """
        github_token = await self._github.exchange_code_for_token(
            code=code,
            client_id=settings.github_client_id,
            client_secret=settings.github_client_secret,
            redirect_uri=settings.github_redirect_uri,
        )

        user = await self._github.get_user(github_token)
        logger.info("Authenticated user: %s (id=%s)", user.login, user.id)

        # El github_token va en el JWT para hacer llamadas on-demand
        token_payload = {
            "sub": str(user.id),
            "login": user.login,
            "github_token": github_token,
        }

        return {
            "access_token": create_access_token(token_payload),
            "refresh_token": create_refresh_token({"sub": str(user.id), "login": user.login}),
            "token_type": "bearer",
            "user": user.model_dump(by_alias=False),
        }

    @staticmethod
    def refresh_access_token(refresh_token: str) -> dict:
        """
        Valida el refresh token y emite un nuevo access token.
        Nota: el nuevo access token NO contendrá el github_token
        ya que este no se guarda en el refresh token por seguridad.
        El usuario deberá re-autenticarse con GitHub para operaciones
        que requieran el token de GitHub.
        """
        payload = decode_token(refresh_token, expected_type="refresh")
        new_payload = {"sub": payload["sub"], "login": payload["login"]}
        return {
            "access_token": create_access_token(new_payload),
            "token_type": "bearer",
        }
