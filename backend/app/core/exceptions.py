"""
DevMatch — Excepciones de Dominio
Jerarquía de errores personalizados mapeados a HTTP status codes.
"""
from fastapi import HTTPException, status


class DevMatchException(HTTPException):
    """Base de todas las excepciones del dominio."""


class UnauthorizedException(DevMatchException):
    def __init__(self, detail: str = "No autenticado."):
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail)


class ForbiddenException(DevMatchException):
    def __init__(self, detail: str = "Acceso denegado."):
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail)


class NotFoundException(DevMatchException):
    def __init__(self, detail: str = "Recurso no encontrado."):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


class ExternalServiceException(DevMatchException):
    def __init__(self, service: str, detail: str = ""):
        super().__init__(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Error en servicio externo '{service}': {detail}",
        )


class RateLimitException(DevMatchException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Demasiadas solicitudes. Intenta de nuevo en un momento.",
        )
