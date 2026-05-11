"""Seed the local SQLite database with mock football data."""

from __future__ import annotations

from pathlib import Path

from app.config import DATA_DIR
from app.database import (
    insert_match,
    insert_player,
    insert_tactical_profile,
    insert_team,
    load_json_file,
    reset_database,
)


def seed_database(reset: bool = True, include_memory: bool = True) -> dict[str, int | str]:
    if reset:
        reset_database()

    teams = load_json_file(DATA_DIR / "teams.json")
    players = load_json_file(DATA_DIR / "players.json")
    matches = load_json_file(DATA_DIR / "matches.json")
    tactical_profiles = load_json_file(DATA_DIR / "tactical_profiles.json")

    for team in teams:
        insert_team(team)
    for player in players:
        insert_player(player)
    for match in matches:
        insert_match(match)
    for profile in tactical_profiles:
        insert_tactical_profile(profile)

    memory_status = "skipped"
    if include_memory:
        memory_status = _seed_memory(tactical_profiles, matches)

    return {
        "teams": len(teams),
        "players": len(players),
        "matches": len(matches),
        "tactical_profiles": len(tactical_profiles),
        "memory": memory_status,
    }


def _seed_memory(tactical_profiles: list[dict], matches: list[dict]) -> str:
    try:
        from agent.memory import add_tactical_note
    except Exception as exc:  # pragma: no cover - depends on optional chromadb install.
        return f"unavailable: {exc}"

    try:
        for profile in tactical_profiles:
            text = (
                f"Perfil tático mockado de {profile['team']}. "
                f"Saída de bola: {profile['buildup']}. Pressão: {profile['pressing']}. "
                f"Bloco defensivo: {profile['defensive_block']}. "
                f"Vulnerabilidades: {', '.join(profile.get('vulnerabilities', []))}."
            )
            add_tactical_note(profile["team"], text)

        for match in matches:
            involved = {match["home_team"], match["away_team"]}
            text = (
                f"Partida mockada {match['home_team']} x {match['away_team']} terminou {match['score']}. "
                f"Destaques táticos: {', '.join(match.get('tactical_highlights', []))}. "
                f"Pontos observados: {', '.join(match.get('observed_points', []))}."
            )
            for team in involved:
                add_tactical_note(team, text)
    except Exception as exc:  # pragma: no cover - defensive fallback.
        return f"error: {exc}"

    return "seeded"


def data_files_exist(data_dir: Path = DATA_DIR) -> bool:
    return all(
        (data_dir / filename).exists()
        for filename in ("teams.json", "players.json", "matches.json", "tactical_profiles.json")
    )


if __name__ == "__main__":
    print(seed_database())

