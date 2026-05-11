"""Match plan generation from local tools."""

from __future__ import annotations

from typing import Any

from app.database import get_matches_for_team, get_tactical_profile, get_team
from tools.lineup_builder import build_lineup
from tools.opponent_analyzer import analyze_opponent
from tools.tactical_analyzer import analyze_formation


def generate_match_plan(
    team: str,
    opponent: str,
    context: str | None = None,
    formation: str | None = None,
) -> dict[str, Any]:
    team_data = get_team(team)
    opponent_data = get_team(opponent)
    if not team_data:
        return {"error": "Meu time não encontrado na base local."}
    if not opponent_data:
        return {"error": "Adversário não encontrado na base local."}

    recommended_formation = formation or _choose_recommended_formation(team_data, opponent)
    lineup = build_lineup(team, recommended_formation, opponent=opponent, strategy=context)
    tactical = analyze_formation(team, recommended_formation, opponent=opponent)
    opponent_analysis = analyze_opponent(opponent)
    own_profile = get_tactical_profile(team) or {}
    opponent_profile = get_tactical_profile(opponent) or {}

    return {
        "contexto_da_partida": context or "Contexto específico não informado.",
        "dados_disponiveis": [
            "Base local mockada de times, jogadores, partidas e perfis táticos.",
            "Memória vetorial pode complementar se houver notas manuais cadastradas.",
            "Não há garantia de dados atuais de lesões, suspensões, escalações reais ou estatísticas recentes.",
        ],
        "leitura_do_meu_time": _own_team_read(team_data, own_profile, tactical),
        "leitura_do_adversario": opponent_analysis,
        "formacao_recomendada": recommended_formation,
        "escalacao_sugerida": lineup,
        "plano_com_bola": _with_ball_plan(own_profile, opponent_profile),
        "plano_sem_bola": _without_ball_plan(own_profile, opponent_profile),
        "gatilhos_de_pressao": _pressing_triggers(opponent_profile),
        "como_explorar_o_adversario": opponent_analysis.get("spaces_to_explore", []),
        "como_neutralizar_o_adversario": _neutralize_plan(opponent_analysis),
        "bola_parada": _set_piece_plan(own_profile, opponent_profile),
        "riscos_do_plano": _plan_risks(lineup, tactical, opponent_analysis),
        "plano_b": _plan_b(recommended_formation),
        "substituicoes_sugeridas": _substitution_plan(lineup),
        "resumo_executivo": _executive_summary(team, opponent, recommended_formation),
        "historico_mockado": get_matches_for_team(team)[:3],
        "data_notice": "Plano gerado com dados mockados de exemplo.",
    }


def _choose_recommended_formation(team_data: dict[str, Any], opponent: str) -> str:
    formations = team_data.get("common_formations") or ["4-3-3"]
    opponent_profile = get_tactical_profile(opponent) or {}
    vulnerabilities = " ".join(opponent_profile.get("vulnerabilities", [])).lower()
    if "corredor" in vulnerabilities and "4-3-3" in formations:
        return "4-3-3"
    if "entrelinha" in vulnerabilities and "4-2-3-1" in formations:
        return "4-2-3-1"
    return formations[0]


def _own_team_read(team_data: dict[str, Any], profile: dict[str, Any], tactical: dict[str, Any]) -> dict[str, Any]:
    return {
        "estilo": team_data["playing_style"],
        "pontos_fortes": team_data.get("strengths", []),
        "pontos_fracos": team_data.get("weaknesses", []),
        "perfil": {
            "saida_de_bola": profile.get("buildup", "não informada"),
            "pressao": profile.get("pressing", "não informada"),
            "bloco": profile.get("defensive_block", "não informado"),
        },
        "compatibilidade_formacao": tactical.get("compatibility_score"),
    }


def _with_ball_plan(own_profile: dict[str, Any], opponent_profile: dict[str, Any]) -> list[str]:
    return [
        f"Usar a saída de bola cadastrada: {own_profile.get('buildup', 'não informada')}.",
        "Atrair pressão antes de acelerar, evitando passe vertical sem apoio.",
        "Explorar vulnerabilidades do adversário com circulação para o lado fraco.",
        f"Considerar transição ofensiva do meu time: {own_profile.get('offensive_transition', 'não informada')}.",
    ]


def _without_ball_plan(own_profile: dict[str, Any], opponent_profile: dict[str, Any]) -> list[str]:
    return [
        f"Organizar bloco conforme perfil local: {own_profile.get('defensive_block', 'não informado')}.",
        "Fechar corredor central e orientar o adversário para zonas de menor risco.",
        f"Transição defensiva prioritária: {own_profile.get('defensive_transition', 'não informada')}.",
        f"Respeitar a saída adversária: {opponent_profile.get('buildup', 'não informada')}.",
    ]


def _pressing_triggers(opponent_profile: dict[str, Any]) -> list[str]:
    return [
        "Passe recuado para zagueiro de pior perfil técnico.",
        "Domínio orientado para a lateral sem apoio por dentro.",
        "Bola no goleiro com corpo fechado para um lado.",
        f"Quando o adversário tentar saída: {opponent_profile.get('buildup', 'não informada')}.",
    ]


def _neutralize_plan(opponent_analysis: dict[str, Any]) -> list[str]:
    players = opponent_analysis.get("players_to_neutralize", [])
    base = [
        "Negar passe interior para o primeiro organizador.",
        "Evitar faltas laterais próximas da área.",
        "Controlar segunda bola após ligação direta.",
    ]
    if players:
        base.insert(0, f"Dar atenção especial a: {', '.join(players)}.")
    return base


def _set_piece_plan(own_profile: dict[str, Any], opponent_profile: dict[str, Any]) -> dict[str, str]:
    return {
        "ofensiva": own_profile.get(
            "attacking_set_pieces",
            "Atacar primeira trave com bloqueio legal e rebote na entrada da área.",
        ),
        "defensiva": opponent_profile.get(
            "attacking_set_pieces",
            "Proteger zona do primeiro pau, segunda trave e rebote central.",
        ),
    }


def _plan_risks(
    lineup: dict[str, Any],
    tactical: dict[str, Any],
    opponent_analysis: dict[str, Any],
) -> list[str]:
    risks = []
    risks.extend(lineup.get("risks", [])[:3])
    risks.extend(tactical.get("vulnerabilities", [])[:2])
    risks.extend(opponent_analysis.get("main_risks", [])[:2])
    return risks or ["Não tenho dados suficientes para afirmar isso com segurança."]


def _plan_b(formation: str) -> list[str]:
    if formation in {"4-3-3", "4-2-3-1"}:
        return [
            "Se precisar buscar resultado, transformar um volante em meia de chegada.",
            "Se estiver sofrendo transição, prender um lateral e baixar o bloco por 10 minutos.",
        ]
    if formation.startswith("3-"):
        return [
            "Se os alas ficarem presos, migrar para linha de quatro sem bola.",
            "Se houver domínio territorial, liberar ala do lado forte e manter o oposto equilibrando.",
        ]
    return [
        "Ajustar altura do bloco antes de mudar todo o sistema.",
        "Usar substituição para corrigir setor mais pressionado.",
    ]


def _substitution_plan(lineup: dict[str, Any]) -> list[str]:
    bench = lineup.get("bench", [])
    if not bench:
        return ["Não tenho dados suficientes para afirmar isso com segurança."]
    return [
        f"60 minutos: considerar {bench[0]['player']} para {bench[0]['best_use']}.",
        f"70 minutos: considerar {bench[1]['player']} para {bench[1]['best_use']}." if len(bench) > 1 else "70 minutos: preservar última janela de troca.",
        "Últimos 15 minutos: trocar conforme placar, mantendo proteção central.",
    ]


def _executive_summary(team: str, opponent: str, formation: str) -> str:
    return (
        f"Plano base: {team} no {formation} contra {opponent}, com prioridade em equilíbrio central, "
        "ataque aos espaços declarados na base local e cautela para não inventar dados atuais."
    )

