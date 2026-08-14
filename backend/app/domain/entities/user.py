"""DevMatch — Domain Entity: User"""
from pydantic import BaseModel, Field


class GithubUser(BaseModel):
    """Entidad que representa al usuario autenticado desde GitHub."""

    id: int
    login: str
    name: str | None = None
    email: str | None = None
    avatar_url: str | None = None
    bio: str | None = None
    public_repos: int = 0
    followers: int = 0
    following: int = 0
    github_url: str = Field(alias="html_url", default="")

    model_config = {"populate_by_name": True}
