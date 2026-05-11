"""Utilities for reading local team context."""

from __future__ import annotations

from app.database import get_players_by_team, get_tactical_profile, get_team, list_teams


def get_available_team_names() -> list[str]:
    return [team["name"] for team in list_teams()]


def get_team_context(team_name: str) -> dict:
    team = get_team(team_name)
    if not team:
        return {"error": "Time não encontrado na base local."}

    return {
        "team": team,
        "players": get_players_by_team(team_name),
        "tactical_profile": get_tactical_profile(team_name),
        "data_notice": "Dados mockados de exemplo, não representam informações atuais.",
    }


def summarize_team(team_name: str) -> str:
    context = get_team_context(team_name)
    if "error" in context:
        return context["error"]

    team = context["team"]
    profile = context["tactical_profile"] or {}
    return (
        f"{team['name']} | Técnico: {team['coach']} | Estádio: {team['stadium']}\n"
        f"Formações comuns: {', '.join(team['common_formations'])}\n"
        f"Estilo: {team['playing_style']}\n"
        f"Pontos fortes: {', '.join(team['strengths'])}\n"
        f"Pontos fracos: {', '.join(team['weaknesses'])}\n"
        f"Perfil tático: saída {profile.get('buildup', 'não informada')}; "
        f"pressão {profile.get('pressing', 'não informada')}; "
        f"bloco {profile.get('defensive_block', 'não informado')}."
    )

