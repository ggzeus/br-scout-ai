"""Rule-based lineup builder for the MVP."""

from __future__ import annotations

from statistics import mean
from typing import Any

from app.database import get_players_by_team, get_team


FORMATION_SLOTS: dict[str, list[tuple[str, str]]] = {
    "4-3-3": [
        ("Goleiro", "GK"),
        ("Lateral direito", "RB"),
        ("Zagueiro direito", "CB"),
        ("Zagueiro esquerdo", "CB"),
        ("Lateral esquerdo", "LB"),
        ("Volante", "DM"),
        ("Meio-campista direito", "CM"),
        ("Meio-campista esquerdo", "CM"),
        ("Ponta direita", "RW"),
        ("Centroavante", "ST"),
        ("Ponta esquerda", "LW"),
    ],
    "4-2-3-1": [
        ("Goleiro", "GK"),
        ("Lateral direito", "RB"),
        ("Zagueiro direito", "CB"),
        ("Zagueiro esquerdo", "CB"),
        ("Lateral esquerdo", "LB"),
        ("Primeiro volante", "DM"),
        ("Segundo volante", "DM"),
        ("Ponta direita", "RW"),
        ("Meia central", "AM"),
        ("Ponta esquerda", "LW"),
        ("Centroavante", "ST"),
    ],
    "4-4-2": [
        ("Goleiro", "GK"),
        ("Lateral direito", "RB"),
        ("Zagueiro direito", "CB"),
        ("Zagueiro esquerdo", "CB"),
        ("Lateral esquerdo", "LB"),
        ("Meia direita", "RM"),
        ("Volante", "DM"),
        ("Meio-campista", "CM"),
        ("Meia esquerda", "LM"),
        ("Segundo atacante", "SS"),
        ("Centroavante", "ST"),
    ],
    "3-5-2": [
        ("Goleiro", "GK"),
        ("Zagueiro direito", "CB"),
        ("Zagueiro central", "CB"),
        ("Zagueiro esquerdo", "CB"),
        ("Ala direito", "RWB"),
        ("Volante", "DM"),
        ("Meio-campista", "CM"),
        ("Meia central", "AM"),
        ("Ala esquerdo", "LWB"),
        ("Segundo atacante", "SS"),
        ("Centroavante", "ST"),
    ],
    "3-4-3": [
        ("Goleiro", "GK"),
        ("Zagueiro direito", "CB"),
        ("Zagueiro central", "CB"),
        ("Zagueiro esquerdo", "CB"),
        ("Ala direito", "RWB"),
        ("Volante", "DM"),
        ("Meio-campista", "CM"),
        ("Ala esquerdo", "LWB"),
        ("Ponta direita", "RW"),
        ("Centroavante", "ST"),
        ("Ponta esquerda", "LW"),
    ],
    "4-1-4-1": [
        ("Goleiro", "GK"),
        ("Lateral direito", "RB"),
        ("Zagueiro direito", "CB"),
        ("Zagueiro esquerdo", "CB"),
        ("Lateral esquerdo", "LB"),
        ("Volante fixo", "DM"),
        ("Meia direita", "RM"),
        ("Meio-campista direito", "CM"),
        ("Meio-campista esquerdo", "CM"),
        ("Meia esquerda", "LM"),
        ("Centroavante", "ST"),
    ],
}


POSITION_FAMILIES: dict[str, set[str]] = {
    "GK": {"GK"},
    "RB": {"RB", "RWB"},
    "LB": {"LB", "LWB"},
    "CB": {"CB", "DM"},
    "DM": {"DM", "CM", "CB"},
    "CM": {"CM", "DM", "AM"},
    "AM": {"AM", "CM", "SS"},
    "RW": {"RW", "RM", "RWB", "SS"},
    "LW": {"LW", "LM", "LWB", "SS"},
    "RM": {"RM", "RW", "RB", "RWB", "CM"},
    "LM": {"LM", "LW", "LB", "LWB", "CM"},
    "RWB": {"RWB", "RB", "RM", "RW"},
    "LWB": {"LWB", "LB", "LM", "LW"},
    "SS": {"SS", "ST", "AM", "RW", "LW"},
    "ST": {"ST", "SS", "RW", "LW"},
}


OFFENSIVE_POSITIONS = {"RW", "LW", "ST", "SS", "AM"}
DEFENSIVE_POSITIONS = {"GK", "RB", "LB", "CB", "RWB", "LWB", "DM"}
MIDFIELD_POSITIONS = {"DM", "CM", "AM", "RM", "LM"}
BACKLINE_POSITIONS = {"GK", "RB", "LB", "CB", "RWB", "LWB"}
UNAVAILABLE_STATUSES = {"lesionado", "suspenso"}


def supported_formations() -> list[str]:
    return list(FORMATION_SLOTS.keys())


def build_lineup(
    team: str,
    formation: str,
    opponent: str | None = None,
    strategy: str | None = None,
) -> dict[str, Any]:
    formation = formation.strip()
    if formation not in FORMATION_SLOTS:
        return {
            "team": team,
            "formation": formation,
            "error": f"Formação não suportada. Use uma destas: {', '.join(supported_formations())}.",
        }

    team_data = get_team(team)
    players = get_players_by_team(team)
    if not team_data or not players:
        return {
            "team": team,
            "formation": formation,
            "error": "Time não encontrado ou sem jogadores cadastrados na base local.",
        }

    selected: list[dict[str, Any]] = []
    used_player_names: set[str] = set()
    warnings: list[str] = []

    available_players = [
        player for player in players if _normalize_status(player["status"]) not in UNAVAILABLE_STATUSES
    ]

    for slot_label, slot_code in FORMATION_SLOTS[formation]:
        candidate, fit_label = _choose_player(slot_code, available_players, used_player_names)
        if not candidate:
            warnings.append(f"Não há jogador disponível suficiente para {slot_label}.")
            continue

        used_player_names.add(candidate["name"])
        selected.append(
            {
                "slot": slot_label,
                "role_code": slot_code,
                "player": candidate["name"],
                "primary_position": candidate["primary_position"],
                "position_fit": fit_label,
                "status": candidate["status"],
                "attributes": _player_attributes(candidate),
            }
        )

    bench = _build_bench(available_players, used_player_names)

    if len(selected) < 11:
        warnings.append(
            "Não tenho dados suficientes para afirmar isso com segurança: elenco disponível incompleto para fechar XI ideal."
        )

    doubt_players = [item["player"] for item in selected if _normalize_status(item["status"]) == "dúvida"]
    if doubt_players:
        warnings.append(f"Jogadores marcados como dúvida usados no XI: {', '.join(doubt_players)}.")

    return {
        "team": team_data["name"],
        "formation": formation,
        "opponent": opponent,
        "strategy": strategy,
        "starting_xi": selected,
        "bench": bench,
        "sector_justification": _sector_justification(selected, formation, strategy),
        "strengths": _lineup_strengths(selected, formation, team_data),
        "risks": _lineup_risks(selected, formation, team_data, warnings),
        "warnings": warnings,
        "data_notice": "Dados mockados de exemplo; não representam escalações atuais.",
    }


def _choose_player(
    slot_code: str,
    players: list[dict[str, Any]],
    used_player_names: set[str],
) -> tuple[dict[str, Any] | None, str]:
    candidates = [player for player in players if player["name"] not in used_player_names]
    if not candidates:
        return None, ""

    scored = sorted(
        ((_fit_score(player, slot_code), player) for player in candidates),
        key=lambda item: item[0],
        reverse=True,
    )
    score, player = scored[0]
    if score >= 100:
        fit = "posição principal"
    elif score >= 80:
        fit = "posição alternativa"
    elif score >= 60:
        fit = "adaptação aceitável"
    else:
        fit = "improvisação"
    return player, fit


def _fit_score(player: dict[str, Any], slot_code: str) -> int:
    primary = player["primary_position"]
    alternatives = set(player.get("alternative_positions") or [])
    family = POSITION_FAMILIES.get(slot_code, {slot_code})

    score = 0
    if primary == slot_code:
        score = 110
    elif slot_code in alternatives:
        score = 95
    elif primary in family:
        score = 80
    elif alternatives.intersection(family):
        score = 70
    else:
        score = 35

    attributes = _player_attributes(player)
    if slot_code in DEFENSIVE_POSITIONS:
        score += round((attributes["marking"] + attributes["aerial"]) / 25)
    elif slot_code in MIDFIELD_POSITIONS:
        score += round((attributes["passing"] + attributes["creativity"] + attributes["marking"]) / 35)
    elif slot_code in OFFENSIVE_POSITIONS:
        score += round((attributes["finishing"] + attributes["creativity"] + attributes["speed"]) / 35)

    if _normalize_status(player["status"]) == "dúvida":
        score -= 8

    return score


def _build_bench(players: list[dict[str, Any]], used_player_names: set[str], limit: int = 7) -> list[dict[str, Any]]:
    remaining = [player for player in players if player["name"] not in used_player_names]
    remaining.sort(
        key=lambda player: (
            player["technical_level"],
            len(player.get("alternative_positions") or []),
            player["speed"] + player["passing"] + player["marking"],
        ),
        reverse=True,
    )
    return [
        {
            "player": player["name"],
            "primary_position": player["primary_position"],
            "status": player["status"],
            "best_use": _bench_use(player),
        }
        for player in remaining[:limit]
    ]


def _bench_use(player: dict[str, Any]) -> str:
    if player["primary_position"] in {"RW", "LW", "SS", "ST"}:
        return "mudar ritmo e atacar espaço"
    if player["primary_position"] in {"DM", "CM", "AM"}:
        return "ajustar controle do meio-campo"
    if player["primary_position"] in {"CB", "RB", "LB", "RWB", "LWB"}:
        return "proteger corredor e recompor linha defensiva"
    return "cobertura de posição específica"


def _sector_justification(
    selected: list[dict[str, Any]],
    formation: str,
    strategy: str | None,
) -> dict[str, str]:
    defense = [item for item in selected if item["role_code"] in BACKLINE_POSITIONS]
    midfield = [item for item in selected if item["role_code"] in MIDFIELD_POSITIONS]
    attack = [item for item in selected if item["role_code"] in OFFENSIVE_POSITIONS]

    strategy_note = f" A estratégia informada foi: {strategy}." if strategy else ""
    return {
        "defesa": (
            f"A estrutura defensiva do {formation} prioriza {len(defense)} peças de contenção e cobertura. "
            "A escolha favorece encaixe posicional antes de improvisos."
        ),
        "meio_campo": (
            f"O meio tem {len(midfield)} jogadores para organizar circulação, cobrir transição e aproximar linhas."
            f"{strategy_note}"
        ),
        "ataque": (
            f"O ataque usa {len(attack)} peças para profundidade, presença de área e ataque aos corredores."
        ),
    }


def _lineup_strengths(
    selected: list[dict[str, Any]],
    formation: str,
    team_data: dict[str, Any],
) -> list[str]:
    if not selected:
        return ["Não tenho dados suficientes para afirmar isso com segurança."]

    attrs = _aggregate_attributes(selected)
    strengths = [
        f"Base tática do {formation} conversa com formações comuns do clube."
        if formation in team_data.get("common_formations", [])
        else f"O {formation} é utilizável, mas não aparece como uma das formações comuns mockadas do clube.",
        f"Média de passe do XI: {attrs['passing']:.1f}, útil para sustentar posse e saída apoiada.",
        f"Média de marcação do XI: {attrs['marking']:.1f}, importante para equilíbrio pós-perda.",
    ]
    if attrs["speed"] >= 75:
        strengths.append("Boa velocidade média para atacar transições e costas da linha defensiva.")
    if attrs["aerial"] >= 75:
        strengths.append("Boa bola aérea para defender área e atacar faltas laterais/escanteios.")
    return strengths


def _lineup_risks(
    selected: list[dict[str, Any]],
    formation: str,
    team_data: dict[str, Any],
    warnings: list[str],
) -> list[str]:
    risks = list(team_data.get("weaknesses", []))[:3]
    improvised = [item["player"] for item in selected if item["position_fit"] == "improvisação"]
    if improvised:
        risks.append(f"Improvisações podem reduzir automatismos: {', '.join(improvised)}.")
    if formation.startswith("3-"):
        risks.append("Linha de três exige alas disciplinados; perda no corredor pode expor zagueiro lateral.")
    if warnings:
        risks.extend(warnings)
    return risks or ["Risco principal depende do adversário e do contexto da partida."]


def _aggregate_attributes(selected: list[dict[str, Any]]) -> dict[str, float]:
    keys = ["technical_level", "speed", "marking", "passing", "finishing", "creativity", "aerial"]
    return {
        key: mean(item["attributes"][key] for item in selected) if selected else 0.0
        for key in keys
    }


def _player_attributes(player: dict[str, Any]) -> dict[str, int]:
    return {
        "technical_level": int(player.get("technical_level", 0)),
        "speed": int(player.get("speed", 0)),
        "marking": int(player.get("marking", 0)),
        "passing": int(player.get("passing", 0)),
        "finishing": int(player.get("finishing", 0)),
        "creativity": int(player.get("creativity", 0)),
        "aerial": int(player.get("aerial", 0)),
    }


def _normalize_status(status: str) -> str:
    return status.strip().lower()
