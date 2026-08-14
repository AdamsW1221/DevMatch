"""DevMatch — Puerto (contrato) para el cliente de GitHub."""
from abc import ABC, abstractmethod

from app.domain.entities.user import GithubUser


class GithubPort(ABC):
    """
    Contrato abstracto que desacopla los servicios de la implementación
    concreta del cliente de GitHub. Facilita testing y sustitución.
    """

    @abstractmethod
    async def get_user(self, token: str) -> GithubUser:
        """Obtiene información básica del usuario autenticado."""

    @abstractmethod
    async def get_repos(self, token: str, username: str) -> list[dict]:
        """Retorna lista de repositorios del usuario."""

    @abstractmethod
    async def get_repo_languages(
        self, token: str, owner: str, repo: str
    ) -> dict[str, int]:
        """Retorna bytes de código por lenguaje en un repo."""

    @abstractmethod
    async def get_repo_tree(
        self, token: str, owner: str, repo: str, default_branch: str
    ) -> list[str]:
        """Retorna lista de rutas de archivo en el repositorio."""

    @abstractmethod
    async def get_file_content(
        self, token: str, owner: str, repo: str, path: str
    ) -> str | None:
        """Obtiene el contenido crudo de un archivo del repo."""

    @abstractmethod
    async def get_commit_activity(
        self, token: str, owner: str, repo: str
    ) -> list[dict]:
        """Retorna actividad de commits por semana (últimas 52)."""

    @abstractmethod
    async def get_contribution_calendar(
        self, token: str, username: str
    ) -> dict:
        """Retorna el calendario de contribuciones vía GraphQL."""
