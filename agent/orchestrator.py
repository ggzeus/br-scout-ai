"""Agent orchestration layer for BR Scout AI."""

from __future__ import annotations

import json
import re
from typing import Any

from agent.gemini_client import GeminiClient
from agent.memory import get_relevant_context
from agent.prompts import MATCH_PLAN_FORMAT, SYSTEM_PROMPT, build_user_prompt
from agent.response_formatter import (
    format_free_answer,
    format_lineup,
    format_match_plan,
    format_opponent_analysis,
    format_scenario,
)
from tools.lineup_builder import build_lineup
from tools.match_tools import generate_match_plan
from tools.opponent_analyzer import analyze_opponent
from tools.scenario_simulator import simulate_scenario
from tools.team_tools import summarize_team
from tools.tactical_analyzer import analyze_formation


class BRScoutAgent:
    def __init__(self, gemini_client: GeminiClient | None = None) -> None:
        self.gemini = gemini_client or GeminiClient()

    def ask(
        self,
        question: str,
        team: str | None = None,
        opponent: str | None = None,
        formation: str | None = None,
        analysis_type: str | None = None,
    ) -> str:
        intent = self._detect_intent(question, analysis_type)
        local_payload = self._run_local_tool(intent, question, team, opponent, formation)
        local_markdown = self._format_local(intent, local_payload, question, team, opponent)
        memory_context = get_relevant_context(team, opponent, question)
        llm_context = self._build_context(local_payload, memory_context, team, opponent)

        gemini_result = self.gemini.generate_response(
            system_prompt=self._system_prompt_for_intent(intent),
            user_prompt=build_user_prompt(question, intent),
            context=llm_context,
        )

        if gemini_result.ok:
            return gemini_result.text

        return (
            f"{local_markdown}\n\n---\n"
            f"**Observação do sistema:** {gemini_result.text} "
            "A resposta acima foi gerada com as ferramentas locais do MVP."
        )

    def _detect_intent(self, question: str, analysis_type: str | None = None) -> str:
        text = f"{analysis_type or ''} {question}".lower()
        if "escala" in text or "xi" in text or "time titular" in text:
            return "lineup"
        if "plano de jogo" in text or "pré-jogo" in text or "enfrentar" in text:
            return "match_plan"
        if "adversário" in text or "pontos fracos" in text or "neutralizar" in text:
            return "opponent_analysis"
        if any(token in text for token in ("e se", "cenário", "tomar gol", "bloco baixo", "60 minutos", "pressionar alto")):
            return "scenario"
        if "formação" in text or "favorece" in text or "compatibilidade" in text:
            return "tactical_analysis"
        return "free"

    def _run_local_tool(
        self,
        intent: str,
        question: str,
        team: str | None,
        opponent: str | None,
        formation: str | None,
    ) -> dict[str, Any]:
        if intent == "lineup":
            parsed_team, parsed_opponent = _extract_team_and_opponent(question)
            return build_lineup(
                team or parsed_team or "Palmeiras",
                formation or "4-3-3",
                opponent=opponent or parsed_opponent,
            )
        if intent == "opponent_analysis":
            _, parsed_opponent = _extract_team_and_opponent(question)
            return analyze_opponent(opponent or parsed_opponent or _extract_or_default_opponent(question))
        if intent == "match_plan":
            parsed_team, parsed_opponent = _extract_team_and_opponent(question)
            return generate_match_plan(
                team or parsed_team or "Palmeiras",
                opponent or parsed_opponent or "Flamengo",
                context=question,
                formation=formation,
            )
        if intent == "scenario":
            return simulate_scenario(question, team=team, opponent=opponent)
        if intent == "tactical_analysis":
            return analyze_formation(team or _extract_or_default_team(question), formation or "4-3-3", opponent=opponent)
        return {
            "team_context": summarize_team(team) if team else "",
            "opponent_context": summarize_team(opponent) if opponent else "",
            "question": question,
        }

    def _format_local(
        self,
        intent: str,
        payload: dict[str, Any],
        question: str,
        team: str | None,
        opponent: str | None,
    ) -> str:
        if intent == "lineup":
            return format_lineup(payload)
        if intent == "opponent_analysis":
            return format_opponent_analysis(payload)
        if intent == "match_plan":
            return format_match_plan(payload)
        if intent == "scenario":
            return format_scenario(payload)
        if intent == "tactical_analysis":
            return format_free_answer(json.dumps(payload, ensure_ascii=False, indent=2), question)
        context = "\n".join(part for part in (payload.get("team_context"), payload.get("opponent_context")) if part)
        return format_free_answer(context, question)

    def _build_context(
        self,
        payload: dict[str, Any],
        memory_context: str,
        team: str | None,
        opponent: str | None,
    ) -> str:
        return f"""
Times informados:
- Meu time: {team or 'não informado'}
- Adversário: {opponent or 'não informado'}

Dados locais estruturados:
{json.dumps(payload, ensure_ascii=False, indent=2)}

Contexto recuperado da memória vetorial:
{memory_context or 'Nenhuma nota tática relevante encontrada.'}

Aviso obrigatório:
Os dados iniciais são mockados. Não afirme dados atuais sem fonte local explícita.
""".strip()

    def _system_prompt_for_intent(self, intent: str) -> str:
        if intent == "match_plan":
            return f"{SYSTEM_PROMPT}\n\n{MATCH_PLAN_FORMAT}"
        return SYSTEM_PROMPT


def _extract_or_default_team(question: str) -> str:
    team, _ = _extract_team_and_opponent(question)
    return team or _extract_known_team(question) or "Palmeiras"


def _extract_or_default_opponent(question: str) -> str:
    _, opponent = _extract_team_and_opponent(question)
    return opponent or _extract_known_team(question) or "Flamengo"


def _extract_team_and_opponent(question: str) -> tuple[str | None, str | None]:
    known_teams = _known_teams()
    normalized = question.lower()
    team = None
    opponent = None

    for candidate in known_teams:
        escaped = re.escape(candidate.lower())
        if re.search(rf"\b(?:do|da|de)\s+{escaped}\b", normalized):
            team = candidate
            break

    for candidate in known_teams:
        escaped = re.escape(candidate.lower())
        if re.search(rf"\bcontra\s+(?:o\s+|a\s+)?{escaped}\b", normalized):
            opponent = candidate
            break

    return team, opponent


def _extract_known_team(question: str) -> str | None:
    teams = _known_teams()
    normalized = question.lower()
    for team in teams:
        if team.lower() in normalized:
            return team
    return None


def _known_teams() -> list[str]:
    return [
        "Flamengo",
        "Palmeiras",
        "São Paulo",
        "Corinthians",
        "Botafogo",
        "Grêmio",
        "Internacional",
        "Atlético Mineiro",
        "Fluminense",
        "Santos",
    ]
