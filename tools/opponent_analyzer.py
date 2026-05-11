"""Opponent analysis from local tactical profiles."""

from __future__ import annotations

from typing import Any

from app.database import get_players_by_team, get_tactical_profile, get_team


def analyze_opponent(opponent: str) -> dict[str, Any]:
    team = get_team(opponent)
    if not team:
        return {"error": "Adversário não encontrado na base local."}

    profile = get_tactical_profile(opponent) or {}
    players = get_players_by_team(opponent)
    key_players = _key_players(team, players)

    return {
        "opponent": team["name"],
        "probable_formation": team["common_formations"][0] if team["common_formations"] else "Não informada",
        "playing_style": team["playing_style"],
        "how_attacks": _how_attacks(profile, team),
        "how_defends": _how_defends(profile, team),
        "key_players": key_players,
        "spaces_to_explore": _spaces_to_explore(profile, team),
        "main_risks": _main_risks(profile, team, key_players),
        "how_to_press": _pressing_plan(profile),
        "players_to_neutralize": [player["name"] for player in key_players[:3]],
        "data_notice": "Dados mockados de exemplo; não representam escalação ou forma atual.",
    }


def _key_players(team: dict[str, Any], players: list[dict[str, Any]]) -> list[dict[str, Any]]:
    indexed = {player["name"]: player for player in players}
    result = []
    for name in team.get("key_players", []):
        player = indexed.get(name)
        if player:
            result.append(
                {
                    "name": player["name"],
                    "position": player["primary_position"],
                    "traits": player.get("characteristics", []),
                    "status": player["status"],
                }
            )
    return result


def _how_attacks(profile: dict[str, Any], team: dict[str, Any]) -> str:
    return (
        f"Base local indica saída: {profile.get('buildup', 'não informada')}. "
        f"Transição ofensiva: {profile.get('offensive_transition', 'não informada')}. "
        f"Estilo geral: {team.get('playing_style', 'não informado')}."
    )


def _how_defends(profile: dict[str, Any], team: dict[str, Any]) -> str:
    return (
        f"Pressão: {profile.get('pressing', 'não informada')}. "
        f"Bloco defensivo: {profile.get('defensive_block', 'não informado')}. "
        f"Transição defensiva: {profile.get('defensive_transition', 'não informada')}."
    )


def _spaces_to_explore(profile: dict[str, Any], team: dict[str, Any]) -> list[str]:
    spaces = list(profile.get("vulnerabilities", []))
    spaces.extend(team.get("weaknesses", [])[:2])
    if not spaces:
        return ["Não tenho dados suficientes para afirmar isso com segurança."]
    return spaces[:6]


def _main_risks(
    profile: dict[str, Any],
    team: dict[str, Any],
    key_players: list[dict[str, Any]],
) -> list[str]:
    risks = list(team.get("strengths", []))[:3]
    if profile.get("attacking_set_pieces"):
        risks.append(f"Bola parada ofensiva: {profile['attacking_set_pieces']}.")
    if key_players:
        risks.append("Atenção aos jogadores-chave listados na base local.")
    return risks or ["Não tenho dados suficientes para afirmar isso com segurança."]


def _pressing_plan(profile: dict[str, Any]) -> str:
    buildup = profile.get("buildup", "").lower()
    if "curta" in buildup or "apoiada" in buildup:
        return "Orientar pressão nos zagueiros por dentro e fechar passe no volante de apoio."
    if "direta" in buildup or "longa" in buildup:
        return "Controlar segunda bola, não apenas saltar pressão no portador."
    return "Começar com pressão orientada para lateral e ajustar após os primeiros padrões de saída."

