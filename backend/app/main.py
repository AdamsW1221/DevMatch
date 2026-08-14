"""
DevMatch — FastAPI Application Entry Point
Configuración de la app: routers, CORS, rate limiting, lifespan.
"""
import logging
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.api.v1 import auth, jobs, profile
from app.core.config import get_settings
from app.core.exceptions import DevMatchException

logging.basicConfig(level=logging.INFO, format="%(levelname)s:  %(name)s - %(message)s")
logger = logging.getLogger(__name__)
settings = get_settings()


# ── Rate Limiter ──────────────────────────────────────────────────────────────
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[f"{settings.rate_limit_per_minute}/minute"],
)


# ── Lifespan (startup / shutdown) ─────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 DevMatch API starting up — env: %s", settings.app_env)
    yield
    logger.info("👋 DevMatch API shutting down.")


# ── FastAPI App ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="DevMatch API",
    description=(
        "Evalúa perfiles de GitHub y conecta developers con las mejores "
        "oportunidades laborales según su stack técnico real."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


# ── Manejador global de errores de dominio ────────────────────────────────────
@app.exception_handler(DevMatchException)
async def devmatch_exception_handler(request: Request, exc: DevMatchException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail, "status_code": exc.status_code},
    )


# ── Routers ───────────────────────────────────────────────────────────────────
API_PREFIX = "/api/v1"
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(profile.router, prefix=API_PREFIX)
app.include_router(jobs.router, prefix=API_PREFIX)


# ── Health Check ──────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"], summary="Estado del servicio")
def health() -> dict:
    return {"status": "ok", "service": "DevMatch API", "version": "1.0.0"}


@app.get("/", tags=["Health"], include_in_schema=False)
def root() -> dict:
    return {"message": "DevMatch API — visita /docs para ver la documentación."}
