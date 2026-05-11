"""SQLite persistence layer for local football data."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from app.config import settings


def get_connection() -> sqlite3.Connection:
    settings.database_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(settings.database_path)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database() -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS teams (
                name TEXT PRIMARY KEY,
                coach TEXT NOT NULL,
                stadium TEXT NOT NULL,
                common_formations TEXT NOT NULL,
                playing_style TEXT NOT NULL,
                strengths TEXT NOT NULL,
                weaknesses TEXT NOT NULL,
                key_players TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS players (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                team TEXT NOT NULL,
                primary_position TEXT NOT NULL,
                alternative_positions TEXT NOT NULL,
                dominant_foot TEXT NOT NULL,
                characteristics TEXT NOT NULL,
                technical_level INTEGER NOT NULL,
                speed INTEGER NOT NULL,
                marking INTEGER NOT NULL,
                passing INTEGER NOT NULL,
                finishing INTEGER NOT NULL,
                creativity INTEGER NOT NULL,
                aerial INTEGER NOT NULL,
                status TEXT NOT NULL,
                FOREIGN KEY(team) REFERENCES teams(name)
            );

            CREATE TABLE IF NOT EXISTS matches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                home_team TEXT NOT NULL,
                away_team TEXT NOT NULL,
                score TEXT NOT NULL,
                home_formation TEXT NOT NULL,
                away_formation TEXT NOT NULL,
                tactical_highlights TEXT NOT NULL,
                observed_points TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tactical_profiles (
                team TEXT PRIMARY KEY,
                buildup TEXT NOT NULL,
                pressing TEXT NOT NULL,
                defensive_block TEXT NOT NULL,
                offensive_transition TEXT NOT NULL,
                defensive_transition TEXT NOT NULL,
                attacking_set_pieces TEXT NOT NULL,
                defensive_set_pieces TEXT NOT NULL,
                vulnerabilities TEXT NOT NULL,
                FOREIGN KEY(team) REFERENCES teams(name)
            );
            """
        )


def reset_database() -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            DROP TABLE IF EXISTS tactical_profiles;
            DROP TABLE IF EXISTS matches;
            DROP TABLE IF EXISTS players;
            DROP TABLE IF EXISTS teams;
            """
        )
    initialize_database()


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)


def _loads(value: str) -> Any:
    return json.loads(value) if value else None


def _row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    data = dict(row)
    for key in (
        "common_formations",
        "strengths",
        "weaknesses",
        "key_players",
        "alternative_positions",
        "characteristics",
        "tactical_highlights",
        "observed_points",
        "vulnerabilities",
    ):
        if key in data:
            data[key] = _loads(data[key])
    return data


def insert_team(team: dict[str, Any]) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO teams
            (name, coach, stadium, common_formations, playing_style, strengths, weaknesses, key_players)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                team["name"],
                team["coach"],
                team["stadium"],
                _json(team["common_formations"]),
                team["playing_style"],
                _json(team["strengths"]),
                _json(team["weaknesses"]),
                _json(team["key_players"]),
            ),
        )


def insert_player(player: dict[str, Any]) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO players
            (name, team, primary_position, alternative_positions, dominant_foot, characteristics,
             technical_level, speed, marking, passing, finishing, creativity, aerial, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                player["name"],
                player["team"],
                player["primary_position"],
                _json(player.get("alternative_positions", [])),
                player.get("dominant_foot", "direito"),
                _json(player.get("characteristics", [])),
                int(player.get("technical_level", 70)),
                int(player.get("speed", 70)),
                int(player.get("marking", 70)),
                int(player.get("passing", 70)),
                int(player.get("finishing", 70)),
                int(player.get("creativity", 70)),
                int(player.get("aerial", 70)),
                player.get("status", "disponível"),
            ),
        )


def insert_match(match: dict[str, Any]) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO matches
            (home_team, away_team, score, home_formation, away_formation, tactical_highlights, observed_points)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                match["home_team"],
                match["away_team"],
                match["score"],
                match["home_formation"],
                match["away_formation"],
                _json(match.get("tactical_highlights", [])),
                _json(match.get("observed_points", [])),
            ),
        )


def insert_tactical_profile(profile: dict[str, Any]) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO tactical_profiles
            (team, buildup, pressing, defensive_block, offensive_transition, defensive_transition,
             attacking_set_pieces, defensive_set_pieces, vulnerabilities)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                profile["team"],
                profile["buildup"],
                profile["pressing"],
                profile["defensive_block"],
                profile["offensive_transition"],
                profile["defensive_transition"],
                profile["attacking_set_pieces"],
                profile["defensive_set_pieces"],
                _json(profile.get("vulnerabilities", [])),
            ),
        )


def list_teams() -> list[dict[str, Any]]:
    initialize_database()
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM teams ORDER BY name").fetchall()
    return [_row_to_dict(row) for row in rows if row is not None]


def get_team(team_name: str) -> dict[str, Any] | None:
    initialize_database()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM teams WHERE lower(name) = lower(?)",
            (team_name,),
        ).fetchone()
    return _row_to_dict(row)


def get_players_by_team(team_name: str) -> list[dict[str, Any]]:
    initialize_database()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM players WHERE lower(team) = lower(?) ORDER BY primary_position, name",
            (team_name,),
        ).fetchall()
    return [_row_to_dict(row) for row in rows if row is not None]


def get_tactical_profile(team_name: str) -> dict[str, Any] | None:
    initialize_database()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM tactical_profiles WHERE lower(team) = lower(?)",
            (team_name,),
        ).fetchone()
    return _row_to_dict(row)


def get_matches_for_team(team_name: str) -> list[dict[str, Any]]:
    initialize_database()
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM matches
            WHERE lower(home_team) = lower(?) OR lower(away_team) = lower(?)
            ORDER BY id DESC
            """,
            (team_name, team_name),
        ).fetchall()
    return [_row_to_dict(row) for row in rows if row is not None]


def database_has_data() -> bool:
    initialize_database()
    with get_connection() as conn:
        row = conn.execute("SELECT COUNT(*) AS total FROM teams").fetchone()
    return bool(row and row["total"])


def load_json_file(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)

