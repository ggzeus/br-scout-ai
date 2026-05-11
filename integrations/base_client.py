"""Base classes for future football data integrations."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx


@dataclass(frozen=True)
class IntegrationResult:
    ok: bool
    data: Any = None
    error: str | None = None


class BaseFootballDataClient:
    def __init__(self, base_url: str, api_key: str | None = None, timeout: float = 15.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout

    def headers(self) -> dict[str, str]:
        return {}

    def get(self, path: str, params: dict[str, Any] | None = None) -> IntegrationResult:
        url = f"{self.base_url}/{path.lstrip('/')}"
        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.get(url, params=params, headers=self.headers())
                response.raise_for_status()
                return IntegrationResult(ok=True, data=response.json())
        except Exception as exc:
            return IntegrationResult(ok=False, error=str(exc))

