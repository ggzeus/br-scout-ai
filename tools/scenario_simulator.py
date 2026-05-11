"""Scenario simulator for common match states."""

from __future__ import annotations

from typing import Any

from app.database import get_tactical_profile, get_team


def simulate_scenario(
    question: str,
    team: str | None = None,
    opponent: str | None = None,
) -> dict[str, Any]:
    normalized = question.lower()
    scenario = _detect_scenario(normalized)
    team_data = get_team(team) if team else None
    opponent_profile = get_tactical_profile(opponent) if opponent else None

    response = SCENARIO_PLANS.get(scenario, SCENARIO_PLANS["generic"])
    return {
        "scenario": scenario,
        "team": team,
        "opponent": opponent,
        "diagnosis": response["diagnosis"],
        "practical_actions": response["actions"],
        "substitutions": response["substitutions"],
        "risks": response["risks"],
        "contextual_note": _context_note(team_data, opponent_profile),
        "data_notice": "Simulação tática baseada em princípios e dados locais mockados.",
    }


def _detect_scenario(text: str) -> str:
    if "tomar gol" in text or "gol cedo" in text and "fizer" not in text:
        return "tomando_gol_cedo"
    if "fazer gol" in text or "fizer gol" in text:
        return "fazendo_gol_cedo"
    if "bloco baixo" in text:
        return "adversario_bloco_baixo"
    if "pressionar alto" in text or "pressão alta" in text or "pressionando alto" in text:
        return "adversario_pressao_alta"
    if "expuls" in text:
        return "expulsao"
    if "jogador-chave" in text or "jogador chave" in text or "mal no jogo" in text:
        return "jogador_chave_mal"
    if "lateral" in text and ("explorado" in text or "atacado" in text):
        return "lateral_explorado"
    if "buscar resultado" in text or "perdendo" in text or "60 minutos" in text:
        return "buscar_resultado"
    return "generic"


def _context_note(team_data: dict[str, Any] | None, opponent_profile: dict[str, Any] | None) -> str:
    parts = []
    if team_data:
        parts.append(f"Meu time na base local: {team_data['name']} ({team_data['playing_style']}).")
    if opponent_profile:
        parts.append(
            "Adversário na base local: "
            f"pressão {opponent_profile.get('pressing', 'não informada')}, "
            f"bloco {opponent_profile.get('defensive_block', 'não informado')}."
        )
    return " ".join(parts) if parts else "Sem contexto suficiente de time/adversário para personalizar com segurança."


SCENARIO_PLANS: dict[str, dict[str, list[str] | str]] = {
    "tomando_gol_cedo": {
        "diagnosis": "O risco é acelerar demais o jogo e perder estrutura emocional/tática.",
        "actions": [
            "Manter 5 a 8 minutos de posse mais segura para baixar ansiedade.",
            "Subir laterais/alas de forma alternada, não simultânea.",
            "Atacar o intervalo entre lateral e zagueiro com meia/ponta por dentro.",
        ],
        "substitutions": [
            "Aos 55-65 minutos, trocar um volante pouco progressivo por meia de criação.",
            "Se o adversário baixar bloco, colocar atacante de área ou ponta de 1x1.",
        ],
        "risks": ["Expor transição defensiva ao tentar empatar cedo demais."],
    },
    "fazendo_gol_cedo": {
        "diagnosis": "A vantagem inicial permite controlar risco, mas não recomenda recuar passivamente.",
        "actions": [
            "Manter pressão pós-perda nos primeiros passes do adversário.",
            "Atrair para um lado e acelerar no corredor oposto.",
            "Reduzir faltas laterais desnecessárias.",
        ],
        "substitutions": [
            "Aos 60-70 minutos, reforçar corredor mais atacado.",
            "Guardar uma troca de velocidade para transição contra bloco adiantado.",
        ],
        "risks": ["Recuar demais e permitir cruzamentos/segunda bola em sequência."],
    },
    "adversario_bloco_baixo": {
        "diagnosis": "Contra bloco baixo, o problema central é criar vantagem sem forçar cruzamentos previsíveis.",
        "actions": [
            "Circular com paciência até gerar lado fraco.",
            "Usar meia entrelinhas e lateral por fora para criar 2x1.",
            "Alternar chutes da entrada da área com infiltrações curtas.",
        ],
        "substitutions": [
            "Adicionar meia criativo ou atacante de área se a posse estiver estéril.",
            "Trocar ponta aberto por jogador de diagonal se o corredor estiver congestionado.",
        ],
        "risks": ["Perder a bola por dentro e sofrer transição no primeiro passe vertical."],
    },
    "adversario_pressao_alta": {
        "diagnosis": "Pressão alta pede coragem na primeira saída e plano claro para atacar costas.",
        "actions": [
            "Criar saída de três com volante entre zagueiros ou lateral preso.",
            "Atrair pressão e buscar passe vertical no homem livre.",
            "Usar bola longa orientada para disputa e segunda bola, não chutão aleatório.",
        ],
        "substitutions": [
            "Se a saída estiver quebrando, entrar volante com melhor passe.",
            "Usar atacante mais móvel para atacar profundidade.",
        ],
        "risks": ["Erro técnico próximo da área e inferioridade no rebote central."],
    },
    "expulsao": {
        "diagnosis": "Com um a menos, a prioridade é preservar corredor central e escolher transições pontuais.",
        "actions": [
            "Reorganizar em duas linhas compactas.",
            "Fechar passe interior e induzir cruzamento lateral.",
            "Atacar apenas com corredor forte e apoio curto.",
        ],
        "substitutions": [
            "Retirar um atacante externo se for necessário recompor lateral.",
            "Inserir volante/zagueiro conforme setor perdido.",
        ],
        "risks": ["Ficar sem escape e defender área por tempo excessivo."],
    },
    "jogador_chave_mal": {
        "diagnosis": "Quando um jogador-chave cai de rendimento, o time precisa redistribuir função antes da troca.",
        "actions": [
            "Reduzir volume de ações difíceis para esse jogador por 10 minutos.",
            "Aproximar apoio curto e inverter lado da construção.",
            "Se a perda seguir, trocar sem alterar todo o plano.",
        ],
        "substitutions": [
            "Entrar jogador de função semelhante para preservar desenho.",
            "Se precisar mudar ritmo, usar jogador mais vertical e simplificar saída.",
        ],
        "risks": ["Manter dependência do jogador e tornar o ataque previsível."],
    },
    "lateral_explorado": {
        "diagnosis": "O lateral exposto geralmente indica falha coletiva: cobertura, pressão na bola ou distância do ponta.",
        "actions": [
            "Baixar o ponta do setor para formar 2x1 defensivo.",
            "Orientar volante a cobrir o corredor entre lateral e zagueiro.",
            "Reduzir subida simultânea do lateral oposto até estabilizar.",
        ],
        "substitutions": [
            "Trocar lateral se houver perda física/técnica clara.",
            "Inserir volante de cobertura se o problema for estrutural.",
        ],
        "risks": ["Mexer só no lateral e deixar a origem da jogada livre."],
    },
    "buscar_resultado": {
        "diagnosis": "Para buscar resultado, aumentar presença ofensiva sem desmontar proteção central.",
        "actions": [
            "Transformar volante em meia de chegada se houver controle territorial.",
            "Usar amplitude de um lado e diagonal do outro.",
            "Aumentar volume de bola parada com faltas laterais e escanteios trabalhados.",
        ],
        "substitutions": [
            "Aos 60 minutos perdendo: meia criativo por volante, ponta agressivo por winger conservador.",
            "Aos 75 minutos: segundo atacante e cruzamentos com ocupação real da área.",
        ],
        "risks": ["Virar um time partido, com cinco atacando e cinco defendendo."],
    },
    "generic": {
        "diagnosis": "Não tenho dados suficientes para afirmar isso com segurança, então a resposta fica em princípios táticos.",
        "actions": [
            "Identificar onde está a superioridade: corredor, entrelinha, bola parada ou transição.",
            "Manter proteção central antes de aumentar risco.",
            "Fazer ajuste pequeno primeiro; mudança estrutural só se o padrão persistir.",
        ],
        "substitutions": [
            "Priorizar troca que resolva o problema tático, não apenas nomes de maior impacto.",
        ],
        "risks": ["Confundir sintoma com causa e trocar jogador sem corrigir estrutura."],
    },
}

