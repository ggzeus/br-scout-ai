"""Tactical analysis based on local squad and team profile data."""

from __future__ import annotations

from statistics import mean
from typing import Any

from app.database import get_tactical_profile, get_team
from tools.lineup_builder import build_lineup


def analyze_formation(team: str, formation: str, opponent: str | None = None) -> dict[str, Any]:
    team_data = get_team(team)
    if not team_data:
        return {"error": "Time não encontrado na base local."}

    lineup = build_lineup(team, formation, opponent=opponent)
    if "error" in lineup:
        return lineup

    profile = get_tactical_profile(team) or {}
    xi = lineup["starting_xi"]
    attrs = _average_attributes(xi)
    position_fit = _position_fit_score(xi)
    common_bonus = 10 if formation in team_data.get("common_formations", []) else -4
    compatibility = max(0, min(100, round(position_fit + common_bonus)))

    vulnerabilities = list(profile.get("vulnerabilities", [])) + list(team_data.get("weaknesses", []))
    suggestions = _suggest_adjustments(formation, attrs, vulnerabilities, opponent)

    return {
        "team": team_data["name"],
        "formation": formation,
        "opponent": opponent,
        "compatibility_score": compatibility,
        "offensive_strength": round((attrs["speed"] + attrs["finishing"] + attrs["creativity"]) / 3, 1),
        "defensive_strength": round((attrs["marking"] + attrs["aerial"] + attrs["technical_level"]) / 3, 1),
        "possession_strength": round((attrs["passing"] + attrs["creativity"] + attrs["technical_level"]) / 3, 1),
        "vulnerabilities": vulnerabilities[:6] or ["Não tenho dados suficientes para afirmar isso com segurança."],
        "fit_notes": _fit_notes(lineup),
        "suggested_adjustments": suggestions,
        "data_notice": "Análise baseada em dados mockados locais.",
    }


def compare_against_opponent(team: str, formation: str, opponent: str) -> dict[str, Any]:
    own = analyze_formation(team, formation, opponent=opponent)
    opponent_profile = get_tactical_profile(opponent) or {}
    return {
        "team_analysis": own,
        "opponent_vulnerabilities": opponent_profile.get("vulnerabilities", []),
        "matchup_notes": [
            "Buscar superioridade no setor onde o adversário declara vulnerabilidade na base local.",
            "Ajustar altura da pressão conforme risco de bolas longas nas costas.",
            "Sem dados atuais de escalação do adversário, trate a leitura como hipótese tática.",
        ],
    }


def _average_attributes(xi: list[dict[str, Any]]) -> dict[str, float]:
    keys = ["technical_level", "speed", "marking", "passing", "finishing", "creativity", "aerial"]
    return {
        key: mean(item["attributes"][key] for item in xi) if xi else 0.0
        for key in keys
    }


def _position_fit_score(xi: list[dict[str, Any]]) -> float:
    weights = {
        "posição principal": 90,
        "posição alternativa": 78,
        "adaptação aceitável": 64,
        "improvisação": 42,
    }
    return mean(weights.get(item["position_fit"], 50) for item in xi) if xi else 0.0


def _fit_notes(lineup: dict[str, Any]) -> list[str]:
    notes = []
    for item in lineup["starting_xi"]:
        if item["position_fit"] != "posição principal":
            notes.append(
                f"{item['player']} em {item['slot']}: {item['position_fit']} "
                f"(posição principal: {item['primary_position']})."
            )
    return notes or ["XI com encaixe posicional majoritariamente natural."]


def _suggest_adjustments(
    formation: str,
    attrs: dict[str, float],
    vulnerabilities: list[str],
    opponent: str | None,
) -> list[str]:
    suggestions = []
    if attrs["marking"] < 72:
        suggestions.append("Baixar bloco em momentos sem bola e proteger zona central com volante mais posicional.")
    if attrs["passing"] < 72:
        suggestions.append("Evitar saída curta forçada; alternar ligação no corredor e segunda bola.")
    if attrs["speed"] >= 76:
        suggestions.append("Atacar costas da linha defensiva com diagonais rápidas dos pontas/alas.")
    if formation in {"3-5-2", "3-4-3"}:
        suggestions.append("Treinar basculação dos alas para não abrir o corredor oposto.")
    if vulnerabilities:
        suggestions.append("Criar cobertura específica para a principal vulnerabilidade declarada na base local.")
    if opponent:
        suggestions.append(f"Preparar gatilhos específicos para o comportamento inicial de {opponent}.")
    return suggestions or ["Manter plano base e ajustar conforme comportamento do adversário nos primeiros 15 minutos."]

