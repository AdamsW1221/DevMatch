"""
DevMatch — Core Configuration
Gestión centralizada de settings usando pydantic-settings.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ── App ──────────────────────────────────────
    app_name: str = "DevMatch"
    app_env: str = "development"
    app_port: int = 8000
    debug: bool = False

    # ── JWT ──────────────────────────────────────
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7

    # ── GitHub OAuth ─────────────────────────────
    github_client_id: str
    github_client_secret: str
    github_redirect_uri: str = "http://localhost:8000/api/v1/auth/callback"

    # ── JSearch / RapidAPI ───────────────────────
    rapidapi_key: str
    rapidapi_host: str = "jsearch.p.rapidapi.com"

    # ── Frontend ─────────────────────────────────
    frontend_url: str = "http://localhost:3000"
    frontend_success_url: str = "http://localhost:3000/dashboard"
    frontend_error_url: str = "http://localhost:3000/auth/error"

    # ── Rate Limiting ────────────────────────────
    rate_limit_per_minute: int = 30

    @property
    def github_oauth_url(self) -> str:
        return (
            f"https://github.com/login/oauth/authorize"
            f"?client_id={self.github_client_id}"
            f"&redirect_uri={self.github_redirect_uri}"
            f"&scope=read:user,user:email,repo"
        )


@lru_cache
def get_settings() -> Settings:
    """Cached singleton — evita leer el .env en cada request."""
    return Settings()
