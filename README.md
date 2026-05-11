# BR Scout AI

BR Scout AI é um agente local para análise tática de futebol brasileiro. Ele combina FastAPI, Streamlit, SQLite, ChromaDB e Gemini para montar escalações, analisar adversários, simular cenários e gerar planos de jogo.

Os dados iniciais são mockados e servem apenas para teste. O sistema não afirma escalações atuais, lesões, suspensões, estatísticas recentes ou notícias.

## Funcionalidades

- Base local de times, jogadores, partidas e perfis táticos.
- Montador de escalação para `4-3-3`, `4-2-3-1`, `4-4-2`, `3-5-2`, `3-4-3` e `4-1-4-1`.
- Análise de adversário com estilo, riscos, jogadores-chave e espaços a explorar.
- Gerador de plano de jogo em 16 seções.
- Simulador de cenários de partida.
- Memória tática vetorial com ChromaDB.
- Cliente Gemini via `GEMINI_API_KEY`, com fallback local quando a chave não está configurada.
- Interface Streamlit e API FastAPI.

## Pré-requisito Importante

Use Python 3.11 ou superior. No ambiente inspecionado, `python` apontava para o atalho da Microsoft Store e `py` não estava disponível. Instale Python 3.11+ e confirme:

```powershell
python --version
```

## Instalação

```powershell
cd C:\Users\zeusw\OneDrive\Desktop\BrasileiraoAI\br-scout-ai
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

No Linux/macOS, o comando equivalente para criar o `.env` é:

```bash
cp .env.example .env
```

## Variáveis de Ambiente

Edite `.env`:

```env
GEMINI_API_KEY=sua_chave_do_gemini
GEMINI_MODEL=gemini-2.0-flash
DATABASE_PATH=data/br_scout_ai.db
CHROMA_PATH=data/chroma
```

Sem `GEMINI_API_KEY`, o projeto continua funcionando com análise local baseada nas regras do MVP.

## Popular Dados Iniciais

```powershell
python run.py seed
```

Esse comando cria `data/br_scout_ai.db` e tenta popular a memória Chroma em `data/chroma`.

## Rodar Backend

```powershell
uvicorn app.main:app --reload
```

Acesse:

- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/teams`

## Rodar Interface

```powershell
streamlit run ui/streamlit_app.py
```

A interface permite escolher meu time, adversário, formação, tipo de análise e uma pergunta/contexto adicional.

## Endpoints

- `GET /teams`
- `GET /teams/{team_name}`
- `GET /players/{team_name}`
- `POST /lineup`
- `POST /opponent-analysis`
- `POST /match-plan`
- `POST /ask-agent`
- `POST /memory/tactical-note`

Exemplo:

```powershell
Invoke-RestMethod -Method Post `
  -Uri http://127.0.0.1:8000/lineup `
  -ContentType "application/json" `
  -Body '{"team":"Palmeiras","formation":"4-2-3-1","opponent":"Flamengo"}'
```

## Exemplos de Perguntas

- Monte uma escalação do Palmeiras no 4-2-3-1 contra o Flamengo.
- Como o São Paulo deve enfrentar o Corinthians?
- Quais pontos fracos do Flamengo posso explorar?
- Monte um plano de jogo para o Botafogo contra o Fluminense.
- O que fazer se o adversário jogar em bloco baixo?
- Qual formação favorece mais o Grêmio contra um time que pressiona alto?
- Sugira substituições aos 60 minutos se meu time estiver perdendo.
- Como neutralizar um ponta muito veloz pelo lado direito?
- Como defender melhor bolas paradas?
- Como atacar um 3-5-2?

## Testes

```powershell
pytest
```

Os testes validam escalação, exclusão de jogadores indisponíveis, análise tática, fallback do agente sem Gemini e endpoints básicos.

## Arquitetura Rápida

- `app/`: FastAPI, SQLite, schemas, seed e configuração.
- `agent/`: orquestrador, prompt, Gemini, memória vetorial e formatação.
- `tools/`: ferramentas táticas determinísticas.
- `data/`: JSONs mockados iniciais.
- `integrations/`: clientes preparados para API-Football/CBF no futuro.
- `ui/`: Streamlit.
- `tests/`: testes de MVP.

Fluxo principal:

1. Usuário pergunta pela UI ou API.
2. O orquestrador detecta intenção por palavras-chave.
3. Ferramentas locais buscam SQLite e geram análise estruturada.
4. Memória Chroma recupera notas táticas relevantes.
5. Gemini recebe prompt, dados locais e contexto RAG.
6. Se Gemini falhar ou não houver chave, o sistema responde com fallback local.

## Limitações

- Dados iniciais são fictícios/mockados.
- Não há atualização automática de lesões, suspensões, escalações ou estatísticas atuais.
- A memória vetorial usa embedding local simples por hash, suficiente para MVP, mas inferior a embeddings semânticos reais.
- O classificador de intenção é propositalmente simples.

## Próximos Passos

- Adicionar importação manual por CSV/planilha.
- Integrar API-Football, football-data.org ou fonte oficial quando houver chave.
- Criar painel administrativo para editar jogadores/times.
- Trocar embedding local por embeddings semânticos configuráveis.
- Adicionar histórico de análises e comparação de planos.
- Expandir testes com cenários por formação e validação de API.

