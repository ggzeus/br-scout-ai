"""Streamlit interface for BR Scout AI."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from agent.orchestrator import BRScoutAgent  # noqa: E402
from app.database import database_has_data, initialize_database  # noqa: E402
from app.seed import data_files_exist, seed_database  # noqa: E402
from tools.lineup_builder import supported_formations  # noqa: E402
from tools.team_tools import get_available_team_names  # noqa: E402


st.set_page_config(page_title="BR Scout AI", page_icon="⚽", layout="wide")


def _default_prompt(analysis_type: str, my_team: str, opponent: str, formation: str) -> str:
    if analysis_type == "Plano de jogo":
        return f"Monte um plano de jogo para {my_team} contra {opponent} no {formation}."
    if analysis_type == "Escalação":
        return f"Monte uma escalação do {my_team} no {formation} contra {opponent}."
    if analysis_type == "Análise do adversário":
        return f"Analise o adversário {opponent}."
    if analysis_type == "Simulação de cenário":
        return f"E se {my_team} tomar gol cedo contra {opponent}?"
    return f"Como {my_team} deve enfrentar {opponent}?"


def ensure_data() -> None:
    initialize_database()
    if not database_has_data() and data_files_exist():
        seed_database(reset=True, include_memory=False)


ensure_data()
teams = get_available_team_names()

st.title("BR Scout AI - Agente Tático de Futebol Brasileiro")
st.caption("MVP local com dados mockados. Não representa escalações, lesões, suspensões ou estatísticas atuais.")

with st.sidebar:
    st.header("Configuração")
    my_team = st.selectbox("Meu time", options=teams, index=0 if teams else None)
    opponent_options = [team for team in teams if team != my_team]
    opponent = st.selectbox("Adversário", options=opponent_options, index=0 if opponent_options else None)
    formation = st.selectbox("Formação desejada", options=supported_formations(), index=0)
    analysis_type = st.selectbox(
        "Tipo de análise",
        options=[
            "Plano de jogo",
            "Escalação",
            "Análise do adversário",
            "Simulação de cenário",
            "Pergunta livre",
        ],
    )

question = st.text_area(
    "Pergunta/contexto adicional",
    height=140,
    placeholder="Ex.: Monte um plano de jogo fora de casa, com cautela nos primeiros 20 minutos.",
)

if st.button("Gerar análise", type="primary", use_container_width=True):
    if not teams:
        st.error("Base local vazia. Rode `python run.py seed`.")
    else:
        prompt = question.strip() or _default_prompt(analysis_type, my_team, opponent, formation)
        with st.spinner("Analisando dados locais e memória tática..."):
            agent = BRScoutAgent()
            answer = agent.ask(
                question=prompt,
                team=my_team,
                opponent=opponent,
                formation=formation,
                analysis_type=analysis_type,
            )
        st.markdown(answer)
