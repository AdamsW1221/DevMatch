"""
DevMatch — GitHub Client (Adaptador)
Implementa GithubPort usando la API REST v3 y GraphQL de GitHub.
"""
import base64
import logging
from typing import Any

import httpx

from app.core.exceptions import ExternalServiceException
from app.domain.entities.user import GithubUser
from app.domain.interfaces.github_port import GithubPort

logger = logging.getLogger(__name__)

_REST_BASE = "https://api.github.com"
_GRAPHQL_URL = "https://api.github.com/graphql"

# Máximo de repos a analizar para evitar timeouts
_MAX_REPOS = 30
_MAX_REPOS_FOR_DEEP_ANALYSIS = 10


def _headers(token: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


class GithubClient(GithubPort):
    """Adaptador concreto de la API de GitHub."""

    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self._client = client or httpx.AsyncClient(timeout=20.0)

    async def _get(self, token: str, path: str, **params: Any) -> Any:
        url = f"{_REST_BASE}{path}"
        try:
            resp = await self._client.get(url, headers=_headers(token), params=params)
            resp.raise_for_status()
            return resp.json()
        except httpx.HTTPStatusError as exc:
            logger.error("GitHub API error %s → %s", path, exc.response.status_code)
            raise ExternalServiceException("GitHub", str(exc)) from exc
        except httpx.RequestError as exc:
            raise ExternalServiceException("GitHub", str(exc)) from exc

    async def get_user(self, token: str) -> GithubUser:
        data = await self._get(token, "/user")
        return GithubUser(**data)

    async def get_repos(self, token: str, username: str) -> list[dict]:
        repos: list[dict] = []
        page = 1
        while len(repos) < _MAX_REPOS:
            page_data = await self._get(
                token,
                f"/users/{username}/repos",
                type="owner",
                sort="pushed",
                per_page=min(100, _MAX_REPOS - len(repos)),
                page=page,
            )
            if not page_data:
                break
            repos.extend(page_data)
            if len(page_data) < 100:
                break
            page += 1
        return repos

    async def get_repo_languages(
        self, token: str, owner: str, repo: str
    ) -> dict[str, int]:
        try:
            return await self._get(token, f"/repos/{owner}/{repo}/languages")
        except ExternalServiceException:
            return {}

    async def get_repo_tree(
        self, token: str, owner: str, repo: str, default_branch: str
    ) -> list[str]:
        try:
            data = await self._get(
                token,
                f"/repos/{owner}/{repo}/git/trees/{default_branch}",
                recursive=1,
            )
            tree = data.get("tree", [])
            return [item["path"] for item in tree if item.get("type") == "blob"]
        except ExternalServiceException:
            return []

    async def get_file_content(
        self, token: str, owner: str, repo: str, path: str
    ) -> str | None:
        try:
            url = f"{_REST_BASE}/repos/{owner}/{repo}/contents/{path}"
            resp = await self._client.get(url, headers=_headers(token))
            if resp.status_code == 404:
                return None
            resp.raise_for_status()
            data = resp.json()
            if data.get("encoding") == "base64":
                return base64.b64decode(data["content"]).decode("utf-8", errors="ignore")
            return data.get("content")
        except Exception:
            return None

    async def get_commit_activity(
        self, token: str, owner: str, repo: str
    ) -> list[dict]:
        try:
            result = await self._get(
                token, f"/repos/{owner}/{repo}/stats/commit_activity"
            )
            return result if isinstance(result, list) else []
        except ExternalServiceException:
            return []

    async def get_contribution_calendar(
        self, token: str, username: str
    ) -> dict:
        query = """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    contributionCount
                    date
                  }
                }
              }
            }
          }
        }
        """
        try:
            resp = await self._client.post(
                _GRAPHQL_URL,
                headers=_headers(token),
                json={"query": query, "variables": {"login": username}},
            )
            resp.raise_for_status()
            data = resp.json()
            return (
                data.get("data", {})
                .get("user", {})
                .get("contributionsCollection", {})
                .get("contributionCalendar", {})
            )
        except Exception as exc:
            logger.warning("GraphQL calendar failed: %s", exc)
            return {}

    async def exchange_code_for_token(
        self, code: str, client_id: str, client_secret: str, redirect_uri: str
    ) -> str:
        """Intercambia el OAuth code por un access token de GitHub."""
        try:
            resp = await self._client.post(
                "https://github.com/login/oauth/access_token",
                json={
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "code": code,
                    "redirect_uri": redirect_uri,
                },
                headers={"Accept": "application/json"},
            )
            resp.raise_for_status()
            data = resp.json()
            token = data.get("access_token")
            if not token:
                raise ExternalServiceException(
                    "GitHub OAuth", data.get("error_description", "Sin token")
                )
            return token
        except httpx.RequestError as exc:
            raise ExternalServiceException("GitHub OAuth", str(exc)) from exc
