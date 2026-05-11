"""Small command runner for local project tasks."""

from __future__ import annotations

import argparse
import subprocess
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description="BR Scout AI local runner")
    parser.add_argument("command", choices=["seed", "api", "ui", "chat"], help="Command to run")
    args = parser.parse_args()

    if args.command == "seed":
        from app.seed import seed_database

        result = seed_database(reset=True, include_memory=True)
        print("Seed concluído:", result)
        return 0

    if args.command == "api":
        return subprocess.call([sys.executable, "-m", "uvicorn", "app.main:app", "--reload"])

    if args.command == "ui":
        return subprocess.call([sys.executable, "-m", "streamlit", "run", "ui/streamlit_app.py"])

    if args.command == "chat":
        from agent.orchestrator import BRScoutAgent
        from app.database import initialize_database
        
        print("Inicializando o banco de dados...")
        initialize_database()
        
        agent = BRScoutAgent()
        print("\nBem-vindo ao BR Scout AI! Digite 'sair' para encerrar.")
        
        while True:
            try:
                question = input("\nVocê: ")
                if question.lower() in ("sair", "exit", "quit"):
                    break
                if not question.strip():
                    continue
                
                print("\nAgente: (pensando...)")
                answer = agent.ask(question=question)
                print(f"\nAgente:\n{answer}")
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"\nErro: {e}")
                
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())

