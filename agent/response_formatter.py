"""Markdown response formatting helpers."""

from __future__ import annotations

from typing import Any


def format_lineup(lineup: dict[str, Any]) -> str:
    if "error" in lineup:
        return _error(lineup["error"])

    xi = "\n".join(
        f"- **{item['slot']}**: {item['player']} ({item['position_fit']})"
        for item in lineup.get("starting_xi", [])
    )
    bench = "\n".join(
        f"- {item['player']} ({item['primary_position']}): {item['best_use']}"
        for item in lineup.get("bench", [])
    ) or "- Banco insuficiente na base local."

    sectors = lineup.get("sector_justification", {})
    strengths = _bullets(lineup.get("strengths", []))
    risks = _bullets(lineup.get("risks", []))

    return f"""
## Escalação Sugerida

**Time:** {lineup['team']}  
**Formação:** {lineup['formation']}

### Dados conhecidos
- Base local mockada consultada.
- Status indisponíveis são evitados quando cadastrados como lesionado ou suspenso.

### XI inicial
{xi}

### Banco sugerido
{bench}

### Justificativa por setor
- **Defesa:** {sectors.get('defesa', 'Não informada.')}
- **Meio-campo:** {sectors.get('meio_campo', 'Não informada.')}
- **Ataque:** {sectors.get('ataque', 'Não informada.')}

### Pontos fortes
{strengths}

### Riscos
{risks}

> {lineup.get('data_notice', 'Dados locais de exemplo.')}
""".strip()


def format_opponent_analysis(analysis: dict[str, Any]) -> str:
    if "error" in analysis:
        return _error(analysis["error"])

    key_players = analysis.get("key_players", [])
    key_lines = "\n".join(
        f"- {player['name']} ({player['position']}): {', '.join(player.get('traits', []))}"
        for player in key_players
    ) or "- Não tenho dados suficientes para afirmar isso com segurança."

    return f"""
## Análise do Adversário: {analysis['opponent']}

### Dados conhecidos
- Formação provável pela base local: **{analysis['probable_formation']}**
- Estilo cadastrado: {analysis['playing_style']}
- Dados são mockados e não representam informação atual.

### Como ataca
{analysis['how_attacks']}

### Como defende
{analysis['how_defends']}

### Jogadores-chave
{key_lines}

### Espaços a explorar
{_bullets(analysis.get('spaces_to_explore', []))}

### Riscos principais
{_bullets(analysis.get('main_risks', []))}

### Como pressionar
{analysis.get('how_to_press', 'Não tenho dados suficientes para afirmar isso com segurança.')}
""".strip()


def format_match_plan(plan: dict[str, Any]) -> str:
    if "error" in plan:
        return _error(plan["error"])

    lineup = plan.get("escalacao_sugerida", {})
    xi = "\n".join(
        f"- {item['slot']}: {item['player']}"
        for item in lineup.get("starting_xi", [])
    ) or "- Não tenho dados suficientes para afirmar isso com segurança."

    own = plan.get("leitura_do_meu_time", {})
    opponent = plan.get("leitura_do_adversario", {})
    set_piece = plan.get("bola_parada", {})

    return f"""
## 1. Contexto da Partida
{plan['contexto_da_partida']}

## 2. Dados Disponíveis
{_bullets(plan.get('dados_disponiveis', []))}

## 3. Leitura do Meu Time
- Estilo: {own.get('estilo', 'não informado')}
- Pontos fortes: {', '.join(own.get('pontos_fortes', [])) or 'não informado'}
- Pontos fracos: {', '.join(own.get('pontos_fracos', [])) or 'não informado'}
- Compatibilidade da formação: {own.get('compatibilidade_formacao', 'não calculada')}

## 4. Leitura do Adversário
- Formação provável: {opponent.get('probable_formation', 'não informada')}
- Estilo: {opponent.get('playing_style', 'não informado')}
- Riscos: {', '.join(opponent.get('main_risks', [])) or 'não informado'}

## 5. Formação Recomendada
**{plan['formacao_recomendada']}**

## 6. Escalação Sugerida
{xi}

## 7. Plano com Bola
{_bullets(plan.get('plano_com_bola', []))}

## 8. Plano sem Bola
{_bullets(plan.get('plano_sem_bola', []))}

## 9. Gatilhos de Pressão
{_bullets(plan.get('gatilhos_de_pressao', []))}

## 10. Como Explorar o Adversário
{_bullets(plan.get('como_explorar_o_adversario', []))}

## 11. Como Neutralizar o Adversário
{_bullets(plan.get('como_neutralizar_o_adversario', []))}

## 12. Bola Parada
- Ofensiva: {set_piece.get('ofensiva', 'não informada')}
- Defensiva: {set_piece.get('defensiva', 'não informada')}

## 13. Riscos do Plano
{_bullets(plan.get('riscos_do_plano', []))}

## 14. Plano B
{_bullets(plan.get('plano_b', []))}

## 15. Substituições Sugeridas
{_bullets(plan.get('substituicoes_sugeridas', []))}

## 16. Resumo Executivo
{plan.get('resumo_executivo', 'Não tenho dados suficientes para afirmar isso com segurança.')}
""".strip()


def format_scenario(result: dict[str, Any]) -> str:
    return f"""
## Simulação de Cenário

### Diagnóstico
{result['diagnosis']}

### Recomendações práticas
{_bullets(result.get('practical_actions', []))}

### Substituições
{_bullets(result.get('substitutions', []))}

### Riscos
{_bullets(result.get('risks', []))}

### Contexto usado
{result.get('contextual_note', 'Sem contexto adicional.')}

> {result.get('data_notice', 'Dados locais de exemplo.')}
""".strip()


def format_free_answer(local_context: str, question: str) -> str:
    return f"""
## Resposta do BR Scout AI

### Dados conhecidos
{local_context or 'Não tenho dados suficientes para afirmar isso com segurança.'}

### Inferências táticas
A resposta foi construída com regras locais do MVP. Sem Gemini configurado ou sem dados específicos,
as recomendações devem ser tratadas como hipóteses táticas, não como fatos atuais.

### Recomendações práticas
- Formular o plano a partir da estrutura do elenco disponível.
- Separar o que está confirmado na base local do que é inferência.
- Usar memória tática manual para enriquecer análises futuras.

### Riscos
- Não há dados atuais garantidos sobre lesões, suspensões, escalações reais ou estatísticas recentes.

**Pergunta original:** {question}
""".strip()


def _bullets(items: list[Any]) -> str:
    if not items:
        return "- Não tenho dados suficientes para afirmar isso com segurança."
    return "\n".join(f"- {item}" for item in items)


def _error(message: str) -> str:
    return f"Não tenho dados suficientes para afirmar isso com segurança.\n\nDetalhe: {message}"

