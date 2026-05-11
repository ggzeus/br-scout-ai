from app.seed import seed_database
from tools.tactical_analyzer import analyze_formation


def setup_module() -> None:
    seed_database(reset=True, include_memory=False)


def test_tactical_analyzer_returns_core_fields() -> None:
    result = analyze_formation("Flamengo", "4-2-3-1", opponent="Palmeiras")

    assert result["team"] == "Flamengo"
    assert 0 <= result["compatibility_score"] <= 100
    assert "offensive_strength" in result
    assert "defensive_strength" in result
    assert result["suggested_adjustments"]

