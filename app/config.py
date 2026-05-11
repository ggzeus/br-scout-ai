"""Application configuration.

The project is intentionally local-first. Environment variables can override
the paths below, but the defaults keep everything inside the repository.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    app_name: str = "BR Scout AI"
    database_path: Path = DATA_DIR / "br_scout_ai.db"
    chroma_path: Path = DATA_DIR / "chroma"
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.0-flash"


def get_settings() -> Settings:
    database_path = Path(os.getenv("DATABASE_PATH", str(DATA_DIR / "br_scout_ai.db")))
    chroma_path = Path(os.getenv("CHROMA_PATH", str(DATA_DIR / "chroma")))
    if not database_path.is_absolute():
        database_path = BASE_DIR / database_path
    if not chroma_path.is_absolute():
        chroma_path = BASE_DIR / chroma_path

    return Settings(
        database_path=database_path,
        chroma_path=chroma_path,
        gemini_api_key=os.getenv("GEMINI_API_KEY") or None,
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
    )


settings = get_settings()
DATA_DIR.mkdir(parents=True, exist_ok=True)

