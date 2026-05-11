"""Placeholder client for future CBF data sources."""

from __future__ import annotations

from integrations.base_client import IntegrationResult


class CBFClient:
    """CBF does not expose a stable free public API for this MVP.

    Keep this integration point ready for future scraping, CSV imports, or official feeds.
    """

    def get_competitions(self) -> IntegrationResult:
        return IntegrationResult(
            ok=False,
            error="Integração CBF ainda não implementada. Use a base local manual neste MVP.",
        )
