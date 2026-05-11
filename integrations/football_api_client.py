"""Prepared client for a future API-Football integration.

This client is optional. The MVP does not depend on it and works with local data.
"""

from __future__ import annotations

import os
from typing import Any

from integrations.base_client import BaseFootballDataClient, IntegrationResult


class APIFootballClient(BaseFootballDataClient):
    def __init__(self, api_key: str | None = None) -> None:
        super().__init__(
            base_url=os.getenv("API_FOOTBALL_BASE_URL", "https://v3.football.api-sports.io"),
            api_key=api_key or os.getenv("API_FOOTBALL_KEY"),
        )

    def headers(self) -> dict[str, str]:
        return {"x-apisports-key": self.api_key or ""}

    def search_team(self, name: str) -> IntegrationResult:
        if not self.api_key:
            return IntegrationResult(
                ok=False,
                error="API_FOOTBALL_KEY não configurada. O MVP segue funcionando com dados locais.",
            )
        return self.get("/teams", params={"search": name})

    def get_fixtures(self, team_id: int, season: int, league: int | None = None) -> IntegrationResult:
        params: dict[str, Any] = {"team": team_id, "season": season}
        if league:
            params["league"] = league
        return self.get("/fixtures", params=params)

