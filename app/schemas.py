"""Pydantic request and response schemas for the local API."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class LineupRequest(BaseModel):
    team: str = Field(..., examples=["Palmeiras"])
    formation: str = Field(..., examples=["4-2-3-1"])
    opponent: str | None = Field(default=None, examples=["Flamengo"])
    strategy: str | None = Field(default=None, examples=["pressionar alto no início"])


class OpponentAnalysisRequest(BaseModel):
    opponent: str = Field(..., examples=["Flamengo"])


class MatchPlanRequest(BaseModel):
    team: str = Field(..., examples=["Botafogo"])
    opponent: str = Field(..., examples=["Fluminense"])
    context: str | None = Field(default=None, examples=["Jogo fora de casa, empate é aceitável"])
    formation: str | None = Field(default=None, examples=["4-3-3"])


class AskAgentRequest(BaseModel):
    question: str = Field(..., examples=["Como atacar um 3-5-2?"])
    team: str | None = Field(default=None, examples=["Grêmio"])
    opponent: str | None = Field(default=None, examples=["Internacional"])
    formation: str | None = Field(default=None, examples=["4-1-4-1"])
    analysis_type: str | None = Field(default=None, examples=["Plano de jogo"])


class AddTacticalNoteRequest(BaseModel):
    team: str
    text: str


class APIResponse(BaseModel):
    data: Any
    note: str | None = None

