"""DevMatch — Domain Entity: ProfileAnalysis & ProfileScore"""
from enum import Enum
from pydantic import BaseModel, Field


# ─── Enumeraciones ─────────────────────────────────────────────────────────────

class ActivityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


class CodeLanguage(str, Enum):
    ENGLISH = "english"
    SPANISH = "spanish"
    MIXED = "mixed"
    UNKNOWN = "unknown"


class ArchitecturePattern(str, Enum):
    MVC = "mvc"
    CLEAN = "clean_architecture"
    HEXAGONAL = "hexagonal"
    FEATURE_BASED = "feature_based"
    LAYERED = "layered"
    MONOLITHIC = "monolithic"
    MICROSERVICES = "microservices"
    UNKNOWN = "unknown"


# ─── Entidades de Análisis ─────────────────────────────────────────────────────

class LanguageStats(BaseModel):
    """Estadísticas de lenguajes de programación usados."""
    primary: str
    distribution: dict[str, float] = Field(
        description="Porcentaje de uso por lenguaje (0-100)"
    )
    total_bytes: int = 0


class TechnologyStack(BaseModel):
    """Tecnologías detectadas en los proyectos del usuario."""
    frameworks: list[str] = []
    libraries: list[str] = []
    databases: list[str] = []
    cloud_tools: list[str] = []
    testing_tools: list[str] = []
    devops_tools: list[str] = []


class ActivityStats(BaseModel):
    """Estadísticas de actividad en GitHub."""
    total_contributions_last_year: int = 0
    average_commits_per_week: float = 0.0
    longest_streak_days: int = 0
    active_days_last_year: int = 0
    level: ActivityLevel = ActivityLevel.LOW


class CodeQualitySignals(BaseModel):
    """Señales de calidad del código (heurísticas)."""
    has_readme: bool = False
    has_tests: bool = False
    has_ci_cd: bool = False
    has_linting_config: bool = False
    has_conventional_commits: bool = False
    average_commit_message_length: float = 0.0
    descriptive_naming_score: float = Field(
        default=0.0, ge=0.0, le=1.0,
        description="Score 0-1 de qué tan descriptivos son los nombres de variables/funciones"
    )


class ProfileAnalysis(BaseModel):
    """Resultado completo del análisis del perfil de GitHub."""
    github_login: str
    languages: LanguageStats
    technologies: TechnologyStack
    architecture_patterns: list[ArchitecturePattern] = []
    activity: ActivityStats
    code_quality: CodeQualitySignals
    code_language: CodeLanguage = CodeLanguage.UNKNOWN
    top_repos: list[str] = Field(
        default=[],
        description="Nombres de los repos más representativos"
    )
    total_repos_analyzed: int = 0


# ─── Scoring ───────────────────────────────────────────────────────────────────

class ScoreDimension(BaseModel):
    """Una dimensión individual del score con su valor y peso."""
    score: float = Field(ge=0.0, le=100.0)
    weight: float = Field(ge=0.0, le=1.0)
    label: str
    breakdown: dict[str, str] = {}


class ProfileScore(BaseModel):
    """Evaluación técnica completa del desarrollador (0-100)."""
    overall: float = Field(ge=0.0, le=100.0, description="Score global ponderado")
    languages: ScoreDimension
    activity: ScoreDimension
    code_quality: ScoreDimension
    technology_breadth: ScoreDimension
    architecture: ScoreDimension
    code_language: ScoreDimension
    seniority_label: str = Field(
        description="Junior / Mid-Level / Senior / Lead"
    )
    recommended_roles: list[str] = []
    search_keywords: list[str] = Field(
        description="Keywords usadas para buscar empleos"
    )
