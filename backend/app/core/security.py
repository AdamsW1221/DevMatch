"""
DevMatch — Seguridad y JWT
Firma, generación y validación de tokens JWT.
"""
from datetime import datetime, timedelta, timezone
from typing import Any

from jose import JWTError, jwt

from app.core.config import get_settings
from app.core.exceptions import UnauthorizedException

settings = get_settings()


def _now_utc() -> datetime:
    return datetime.now(tz=timezone.utc)


def create_access_token(payload: dict[str, Any]) -> str:
    """Genera un JWT de acceso de corta duración."""
    expire = _now_utc() + timedelta(minutes=settings.access_token_expire_minutes)
    return jwt.encode(
        {**payload, "exp": expire, "type": "access"},
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


def create_refresh_token(payload: dict[str, Any]) -> str:
    """Genera un JWT de refresco de larga duración."""
    expire = _now_utc() + timedelta(days=settings.refresh_token_expire_days)
    return jwt.encode(
        {**payload, "exp": expire, "type": "refresh"},
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


def decode_token(token: str, expected_type: str = "access") -> dict[str, Any]:
    """
    Decodifica y valida un JWT.
    Lanza UnauthorizedException si el token es inválido o expirado.
    """
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except JWTError as exc:
        raise UnauthorizedException("Token inválido o expirado.") from exc

    if payload.get("type") != expected_type:
        raise UnauthorizedException(f"Se esperaba token de tipo '{expected_type}'.")

    return payload
