"""FastAPI backend for BR Scout AI."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException

from agent.memory import add_tactical_note
from agent.orchestrator import BRScoutAgent
from app.database import (
    database_has_data,
    get_players_by_team,
    get_team,
    initialize_database,
    list_teams,
)
from app.schemas import (
    AddTacticalNoteRequest,
    APIResponse,
    AskAgentRequest,
    LineupRequest,
    MatchPlanRequest,
    OpponentAnalysisRequest,
)
from app.seed import data_files_exist, seed_database
from tools.lineup_builder import build_lineup
from tools.match_tools import generate_match_plan
from tools.opponent_analyzer import analyze_opponent


app = FastAPI(
    title="BR Scout AI",
    description="Agente tático local para futebol brasileiro com FastAPI, SQLite, ChromaDB e Gemini.",
    version="0.1.0",
)


@app.on_event("startup")
def startup() -> None:
    initialize_database()
    if not database_has_data() and data_files_exist():
        seed_database(reset=True, include_memory=False)


@app.get("/")
def root() -> dict[str, str]:
    return {
        "name": "BR Scout AI",
        "status": "online",
        "warning": "Dados iniciais são mockados e não representam informações atuais.",
    }


@app.get("/teams", response_model=APIResponse)
def teams() -> APIResponse:
    return APIResponse(data=list_teams(), note="Dados mockados para teste local.")


@app.get("/teams/{team_name}", response_model=APIResponse)
def team_detail(team_name: str) -> APIResponse:
    team = get_team(team_name)
    if not team:
        raise HTTPException(status_code=404, detail="Time não encontrado na base local.")
    return APIResponse(data=team, note="Dados mockados para teste local.")


@app.get("/players/{team_name}", response_model=APIResponse)
def players(team_name: str) -> APIResponse:
    team = get_team(team_name)
    if not team:
        raise HTTPException(status_code=404, detail="Time não encontrado na base local.")
    return APIResponse(data=get_players_by_team(team_name), note="Dados mockados para teste local.")


@app.post("/lineup", response_model=APIResponse)
def lineup(request: LineupRequest) -> APIResponse:
    result = build_lineup(
        team=request.team,
        formation=request.formation,
        opponent=request.opponent,
        strategy=request.strategy,
    )
    return APIResponse(data=result, note="Escalação gerada com base local mockada.")


@app.post("/opponent-analysis", response_model=APIResponse)
def opponent_analysis(request: OpponentAnalysisRequest) -> APIResponse:
    return APIResponse(
        data=analyze_opponent(request.opponent),
        note="Análise baseada em dados locais mockados.",
    )


@app.post("/match-plan", response_model=APIResponse)
def match_plan(request: MatchPlanRequest) -> APIResponse:
    return APIResponse(
        data=generate_match_plan(
            team=request.team,
            opponent=request.opponent,
            context=request.context,
            formation=request.formation,
        ),
        note="Plano baseado em dados locais mockados.",
    )


@app.post("/ask-agent", response_model=APIResponse)
def ask_agent(request: AskAgentRequest) -> APIResponse:
    agent = BRScoutAgent()
    answer = agent.ask(
        question=request.question,
        team=request.team,
        opponent=request.opponent,
        formation=request.formation,
        analysis_type=request.analysis_type,
    )
    return APIResponse(data={"answer": answer})


@app.post("/memory/tactical-note", response_model=APIResponse)
def create_tactical_note(request: AddTacticalNoteRequest) -> APIResponse:
    note_id = add_tactical_note(request.team, request.text)
    return APIResponse(data={"id": note_id}, note="Nota salva na memória vetorial local.")

