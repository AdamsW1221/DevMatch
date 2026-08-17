"""
DevMatch — GitHub Analyzer Service (Caso de Uso)
Orquesta el análisis profundo de un perfil de GitHub.
Extrae lenguajes, tecnologías, arquitectura, actividad, calidad de código e idioma.
"""
import asyncio
import json
import logging
import re
from collections import Counter
from typing import Any

from app.domain.entities.profile_analysis import (
    ActivityLevel,
    ActivityStats,
    ArchitecturePattern,
    CodeLanguage,
    CodeQualitySignals,
    LanguageStats,
    ProfileAnalysis,
    TechnologyStack,
)
from app.infrastructure.github.github_client import GithubClient

logger = logging.getLogger(__name__)

# ── Detección de frameworks / librerías / DBs ──────────────────────────────────
_FRAMEWORK_MAP: dict[str, list[str]] = {
    # JS/TS
    "react": ["React", "Frontend"],
    "next": ["Next.js", "Frontend", "SSR"],
    "vue": ["Vue.js", "Frontend"],
    "nuxt": ["Nuxt.js", "Frontend", "SSR"],
    "angular": ["Angular", "Frontend"],
    "svelte": ["Svelte", "Frontend"],
    "express": ["Express.js", "Backend"],
    "fastify": ["Fastify", "Backend"],
    "nestjs": ["NestJS", "Backend"],
    "electron": ["Electron", "Desktop"],
    "react-native": ["React Native", "Mobile"],
    # Python
    "fastapi": ["FastAPI", "Backend"],
    "django": ["Django", "Backend"],
    "flask": ["Flask", "Backend"],
    "sqlalchemy": ["SQLAlchemy", "ORM"],
    "celery": ["Celery", "Task Queue"],
    "pydantic": ["Pydantic", "Validation"],
    "pytest": ["Pytest", "Testing"],
    # Java/Kotlin
    "spring": ["Spring Boot", "Backend"],
    "quarkus": ["Quarkus", "Backend"],
    # Go
    "gin": ["Gin", "Backend"],
    "echo": ["Echo", "Backend"],
    "fiber": ["Fiber", "Backend"],
    # Rust
    "actix": ["Actix", "Backend"],
    "axum": ["Axum", "Backend"],
    # PHP
    "laravel": ["Laravel", "Backend"],
    "symfony": ["Symfony", "Backend"],
    # Ruby
    "rails": ["Ruby on Rails", "Backend"],
    # Cloud / DevOps
    "aws-sdk": ["AWS SDK", "Cloud"],
    "google-cloud": ["Google Cloud", "Cloud"],
    "azure": ["Azure SDK", "Cloud"],
    "docker": ["Docker", "DevOps"],
    "kubernetes": ["Kubernetes", "DevOps"],
    "terraform": ["Terraform", "IaC"],
}

_DB_MAP: dict[str, str] = {
    "psycopg2": "PostgreSQL",
    "asyncpg": "PostgreSQL",
    "pg": "PostgreSQL",
    "mysql": "MySQL",
    "pymysql": "MySQL",
    "sqlite3": "SQLite",
    "better-sqlite3": "SQLite",
    "pymongo": "MongoDB",
    "motor": "MongoDB",
    "mongoose": "MongoDB",
    "redis": "Redis",
    "aioredis": "Redis",
    "ioredis": "Redis",
    "elasticsearch": "Elasticsearch",
    "cassandra": "Cassandra",
    "influxdb": "InfluxDB",
    "neo4j": "Neo4j",
    "supabase": "Supabase (PostgreSQL)",
    "firebase": "Firebase (Firestore)",
    "dynamodb": "DynamoDB",
    "prisma": "Prisma ORM",
    "typeorm": "TypeORM",
    "sequelize": "Sequelize",
    "drizzle-orm": "Drizzle ORM",
}

# Indicadores de arquitectura por nombre de directorio
_ARCH_PATTERNS: dict[ArchitecturePattern, set[str]] = {
    ArchitecturePattern.CLEAN: {"domain", "application", "infrastructure", "presentation", "use_cases", "usecases"},
    ArchitecturePattern.HEXAGONAL: {"ports", "adapters", "hexagonal", "driven", "driving"},
    ArchitecturePattern.MVC: {"controllers", "models", "views", "controller", "model", "view"},
    ArchitecturePattern.FEATURE_BASED: {"features", "modules", "feature", "module"},
    ArchitecturePattern.LAYERED: {"services", "repositories", "entities", "dao", "dto"},
    ArchitecturePattern.MICROSERVICES: {"services", "gateway", "broker", "queue"},
}

# Palabras comunes en español que aparecerían en código
_SPANISH_WORDS = {
    "obtener", "crear", "eliminar", "actualizar", "buscar", "guardar",
    "usuario", "producto", "servicio", "repositorio", "controlador",
    "nombre", "apellido", "correo", "contraseña", "fecha", "precio",
    "calcular", "validar", "procesar", "manejar", "ejecutar",
    "lista", "elemento", "resultado", "error", "respuesta",
    "cliente", "pedido", "factura", "pago", "cuenta",
}

_CI_FILES = {".github/workflows", ".travis.yml", "Jenkinsfile", ".circleci", "gitlab-ci.yml"}
_LINT_FILES = {".eslintrc", ".pylintrc", "pyproject.toml", ".flake8", ".prettierrc", "biome.json"}
_TEST_DIRS = {"tests", "test", "__tests__", "spec", "specs", "e2e"}


class GithubAnalyzer:
    """Servicio que analiza en profundidad el perfil de GitHub de un usuario."""

    def __init__(self, client: GithubClient) -> None:
        self._gh = client

    async def analyze(self, github_token: str, username: str) -> ProfileAnalysis:
        """Punto de entrada principal: retorna el ProfileAnalysis completo."""
        logger.info("Starting analysis for user: %s", username)

        repos = await self._gh.get_repos(github_token, username)
        if not repos:
            return self._empty_analysis(username)

        # Análisis concurrente de repositorios
        active_repos = [r for r in repos if not r.get("fork", False)][:30]
        deep_repos = sorted(
            active_repos,
            key=lambda r: r.get("stargazers_count", 0) + r.get("size", 0),
            reverse=True,
        )[:10]

        # Tareas paralelas
        lang_task = self._aggregate_languages(github_token, username, active_repos)
        tech_task = self._detect_technologies(github_token, username, deep_repos)
        arch_task = self._detect_architecture(github_token, username, deep_repos)
        activity_task = self._analyze_activity(github_token, username, active_repos)
        quality_task = self._assess_code_quality(github_token, username, deep_repos)
        lang_detect_task = self._detect_code_language(github_token, username, deep_repos)

        (languages, tech_result, arch_patterns, activity,
         code_quality, code_language) = await asyncio.gather(
            lang_task, tech_task, arch_task,
            activity_task, quality_task, lang_detect_task,
        )

        return ProfileAnalysis(
            github_login=username,
            languages=languages,
            technologies=tech_result,
            architecture_patterns=arch_patterns,
            activity=activity,
            code_quality=code_quality,
            code_language=code_language,
            top_repos=[r["name"] for r in deep_repos[:5]],
            total_repos_analyzed=len(active_repos),
        )

    # ── Lenguajes ────────────────────────────────────────────────────────────────

    async def _aggregate_languages(
        self, token: str, username: str, repos: list[dict]
    ) -> LanguageStats:
        tasks = [
            self._gh.get_repo_languages(token, username, r["name"])
            for r in repos
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        totals: Counter = Counter()
        for r in results:
            if isinstance(r, dict):
                totals.update(r)

        total_bytes = sum(totals.values()) or 1
        distribution = {
            lang: round((bytes_ / total_bytes) * 100, 2)
            for lang, bytes_ in totals.most_common(15)
        }
        primary = totals.most_common(1)[0][0] if totals else "Unknown"
        return LanguageStats(
            primary=primary,
            distribution=distribution,
            total_bytes=total_bytes,
        )

    # ── Tecnologías ──────────────────────────────────────────────────────────────

    async def _detect_technologies(
        self, token: str, username: str, repos: list[dict]
    ) -> TechnologyStack:
        dep_files = {
            "package.json", "requirements.txt", "Pipfile", "pyproject.toml",
            "go.mod", "pom.xml", "build.gradle", "Cargo.toml", "composer.json",
            "Gemfile", "docker-compose.yml", "docker-compose.yaml",
        }
        frameworks: set[str] = set()
        libraries: set[str] = set()
        databases: set[str] = set()
        cloud_tools: set[str] = set()
        testing_tools: set[str] = set()
        devops_tools: set[str] = set()

        # Primero obtenemos los árboles de cada repo en paralelo
        branch_tasks = [
            self._gh.get_repo_tree(token, username, r["name"], r.get("default_branch", "main"))
            for r in repos
        ]
        trees = await asyncio.gather(*branch_tasks, return_exceptions=True)

        # Solo pedimos los archivos que realmente existen en el árbol
        fetch_tasks: list[tuple[str, asyncio.coroutines]] = []
        for repo, tree in zip(repos, trees):
            if isinstance(tree, Exception):
                continue
            # Archivos en raíz y un nivel de profundidad
            existing = {p.split("/")[-1] for p in tree}
            files_to_fetch = dep_files & existing
            for dep_file in files_to_fetch:
                # Buscar la ruta exacta en el árbol
                paths = [p for p in tree if p.endswith(dep_file)]
                path = paths[0] if paths else dep_file
                fetch_tasks.append((dep_file, self._gh.get_file_content(token, username, repo["name"], path)))

        if fetch_tasks:
            file_names, coros = zip(*fetch_tasks)
            contents = await asyncio.gather(*coros, return_exceptions=True)
            for fname, content in zip(file_names, contents):
                if isinstance(content, str) and content:
                    self._parse_dependencies(
                        content, fname,
                        frameworks, libraries, databases,
                        cloud_tools, testing_tools, devops_tools,
                    )

        return TechnologyStack(
            frameworks=sorted(frameworks),
            libraries=sorted(libraries),
            databases=sorted(databases),
            cloud_tools=sorted(cloud_tools),
            testing_tools=sorted(testing_tools),
            devops_tools=sorted(devops_tools),
        )

    def _parse_dependencies(
        self, content: str, filename: str,
        frameworks: set, libraries: set, databases: set,
        cloud: set, testing: set, devops: set,
    ) -> None:
        text = content.lower()

        # Detectar DBs
        for key, db_name in _DB_MAP.items():
            if key in text:
                databases.add(db_name)

        # Detectar frameworks y herramientas
        for key, tags in _FRAMEWORK_MAP.items():
            if key in text:
                name = tags[0]
                category = tags[1] if len(tags) > 1 else ""
                if "Frontend" in tags or "Backend" in tags or "SSR" in tags or "Mobile" in tags or "Desktop" in tags:
                    frameworks.add(name)
                elif "Cloud" in tags:
                    cloud.add(name)
                elif "DevOps" in tags or "IaC" in tags:
                    devops.add(name)
                elif "Testing" in tags:
                    testing.add(name)
                else:
                    libraries.add(name)

        # docker-compose detecta Docker
        if "docker-compose" in filename:
            devops.add("Docker Compose")

        # Herramientas de testing adicionales
        for tool in ["jest", "vitest", "mocha", "chai", "cypress", "playwright", "unittest", "pytest"]:
            if tool in text:
                testing.add(tool.capitalize())

    # ── Arquitectura ─────────────────────────────────────────────────────────────

    async def _detect_architecture(
        self, token: str, username: str, repos: list[dict]
    ) -> list[ArchitecturePattern]:
        pattern_votes: Counter = Counter()

        for repo in repos:
            branch = repo.get("default_branch", "main")
            paths = await self._gh.get_repo_tree(token, username, repo["name"], branch)
            dirs = {p.split("/")[0].lower() for p in paths if "/" in p}
            dirs.update({p.split("/")[1].lower() for p in paths if p.count("/") >= 1})

            for pattern, indicators in _ARCH_PATTERNS.items():
                matches = dirs & indicators
                if len(matches) >= 2:
                    pattern_votes[pattern] += 2
                elif matches:
                    pattern_votes[pattern] += 1

        detected = [p for p, _ in pattern_votes.most_common(3) if pattern_votes[p] >= 2]
        return detected if detected else [ArchitecturePattern.UNKNOWN]

    # ── Actividad ────────────────────────────────────────────────────────────────

    async def _analyze_activity(
        self, token: str, username: str, repos: list[dict]
    ) -> ActivityStats:
        calendar = await self._gh.get_contribution_calendar(token, username)

        total = calendar.get("totalContributions", 0)
        weeks = calendar.get("weeks", [])

        active_days = 0
        longest_streak = 0
        current_streak = 0
        weekly_totals: list[int] = []

        for week in weeks:
            week_total = 0
            for day in week.get("contributionDays", []):
                count = day.get("contributionCount", 0)
                week_total += count
                if count > 0:
                    active_days += 1
                    current_streak += 1
                    longest_streak = max(longest_streak, current_streak)
                else:
                    current_streak = 0
            weekly_totals.append(week_total)

        avg_per_week = sum(weekly_totals) / len(weekly_totals) if weekly_totals else 0.0

        if avg_per_week >= 20:
            level = ActivityLevel.VERY_HIGH
        elif avg_per_week >= 10:
            level = ActivityLevel.HIGH
        elif avg_per_week >= 3:
            level = ActivityLevel.MEDIUM
        else:
            level = ActivityLevel.LOW

        return ActivityStats(
            total_contributions_last_year=total,
            average_commits_per_week=round(avg_per_week, 2),
            longest_streak_days=longest_streak,
            active_days_last_year=active_days,
            level=level,
        )

    # ── Calidad de Código ────────────────────────────────────────────────────────

    async def _assess_code_quality(
        self, token: str, username: str, repos: list[dict]
    ) -> CodeQualitySignals:
        has_readme = False
        has_tests = False
        has_ci = False
        has_lint = False
        has_conventional = False
        commit_lengths: list[float] = []
        naming_scores: list[float] = []

        for repo in repos:
            branch = repo.get("default_branch", "main")
            paths_set = set(await self._gh.get_repo_tree(token, username, repo["name"], branch))
            paths_lower = {p.lower() for p in paths_set}

            if any("readme" in p for p in paths_lower):
                has_readme = True
            if any(d in paths_lower or any(p.startswith(d + "/") for p in paths_lower) for d in _TEST_DIRS):
                has_tests = True
            if any(ci in p for ci in _CI_FILES for p in paths_lower):
                has_ci = True
            if any(lf in p for lf in _LINT_FILES for p in paths_lower):
                has_lint = True

            # Detectar conventional commits desde últimos commits
            commits = await self._gh.get_commit_activity(token, username, repo["name"])
            if commits:
                total_commits = sum(w.get("total", 0) for w in commits)
                if total_commits > 0:
                    commit_lengths.append(float(min(total_commits, 50)))

            # Analizar naming en archivos Python/JS
            score = await self._analyze_naming(token, username, repo, paths_set)
            if score is not None:
                naming_scores.append(score)

        return CodeQualitySignals(
            has_readme=has_readme,
            has_tests=has_tests,
            has_ci_cd=has_ci,
            has_linting_config=has_lint,
            has_conventional_commits=has_conventional,
            average_commit_message_length=round(
                sum(commit_lengths) / len(commit_lengths) if commit_lengths else 0.0, 2
            ),
            descriptive_naming_score=round(
                sum(naming_scores) / len(naming_scores) if naming_scores else 0.5, 2
            ),
        )

    async def _analyze_naming(
        self, token: str, username: str, repo: dict, paths: set[str]
    ) -> float | None:
        """Analiza qué tan descriptivos son los nombres de variables/funciones."""
        source_files = [
            p for p in paths
            if p.endswith((".py", ".js", ".ts", ".go", ".java", ".kt"))
        ][:3]

        if not source_files:
            return None

        scores: list[float] = []
        for path in source_files:
            content = await self._gh.get_file_content(token, username, repo["name"], path)
            if not content:
                continue
            identifiers = re.findall(r'\b([a-zA-Z_][a-zA-Z0-9_]{3,})\b', content)
            if not identifiers:
                continue
            # Penalizar identificadores cortos no descriptivos (a, b, x, tmp, aux...)
            non_descriptive = sum(
                1 for i in identifiers
                if len(i) <= 4 or i.lower() in {"temp", "aux", "foo", "bar", "baz", "test"}
            )
            score = 1.0 - (non_descriptive / len(identifiers))
            scores.append(max(0.0, score))

        return round(sum(scores) / len(scores), 2) if scores else None

    # ── Idioma del código ────────────────────────────────────────────────────────

    async def _detect_code_language(
        self, token: str, username: str, repos: list[dict]
    ) -> CodeLanguage:
        spanish_hits = 0
        total_checked = 0

        for repo in repos[:5]:
            branch = repo.get("default_branch", "main")
            paths = await self._gh.get_repo_tree(token, username, repo["name"], branch)
            source_files = [
                p for p in paths
                if p.endswith((".py", ".js", ".ts", ".go", ".java"))
            ][:2]

            for path in source_files:
                content = await self._gh.get_file_content(token, username, repo["name"], path)
                if not content:
                    continue
                identifiers = set(
                    w.lower() for w in re.findall(r'\b[a-zA-ZáéíóúñÁÉÍÓÚÑ]{4,}\b', content)
                )
                hits = identifiers & _SPANISH_WORDS
                # Presencia de tildes o ñ es definitiva
                has_accents = bool(re.search(r'[áéíóúñÁÉÍÓÚÑ]', content))
                if hits or has_accents:
                    spanish_hits += 1
                total_checked += 1

        if total_checked == 0:
            return CodeLanguage.UNKNOWN
        ratio = spanish_hits / total_checked
        if ratio >= 0.6:
            return CodeLanguage.SPANISH
        if ratio >= 0.2:
            return CodeLanguage.MIXED
        return CodeLanguage.ENGLISH

    # ── Helpers ──────────────────────────────────────────────────────────────────

    @staticmethod
    def _empty_analysis(username: str) -> ProfileAnalysis:
        return ProfileAnalysis(
            github_login=username,
            languages=LanguageStats(primary="Unknown", distribution={}),
            technologies=TechnologyStack(),
            activity=ActivityStats(),
            code_quality=CodeQualitySignals(),
            total_repos_analyzed=0,
        )
