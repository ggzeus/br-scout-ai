from agent.gemini_client import GeminiClient
from agent.orchestrator import BRScoutAgent
from app.seed import seed_database


def setup_module() -> None:
    seed_database(reset=True, include_memory=False)


def test_agent_falls_back_without_gemini_key(monkeypatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    agent = BRScoutAgent(gemini_client=GeminiClient(api_key=""))

    answer = agent.ask(
        "Monte uma escalação do Palmeiras no 4-2-3-1 contra o Flamengo.",
        team="Palmeiras",
        opponent="Flamengo",
        formation="4-2-3-1",
    )

    assert "Escalação Sugerida" in answer
    assert "Gemini não configurado" in answer

def test_agent_handles_scenario() -> None:
    agent = BRScoutAgent()
    answer = agent.ask(
        "E se o adversário jogar em bloco baixo?",
        team="Santos",
        opponent="Corinthians",
        analysis_type="Simulação de cenário",
    )

    assert "Simulação de Cenário" in answer
