from app.seed import seed_database
from tools.lineup_builder import build_lineup, supported_formations


def setup_module() -> None:
    seed_database(reset=True, include_memory=False)


def test_supported_formations_return_eleven_players() -> None:
    for formation in supported_formations():
        result = build_lineup("Palmeiras", formation)
        assert "error" not in result
        assert len(result["starting_xi"]) == 11


def test_unavailable_players_are_not_selected() -> None:
    result = build_lineup("Palmeiras", "3-5-2")
    selected_names = {item["player"] for item in result["starting_xi"]}
    assert "Otávio Reis" not in selected_names

