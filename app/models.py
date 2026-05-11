"""Internal data records used by the local tools."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class TeamRecord:
    name: str
    coach: str
    stadium: str
    common_formations: list[str] = field(default_factory=list)
    playing_style: str = ""
    strengths: list[str] = field(default_factory=list)
    weaknesses: list[str] = field(default_factory=list)
    key_players: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class PlayerRecord:
    name: str
    team: str
    primary_position: str
    alternative_positions: list[str] = field(default_factory=list)
    dominant_foot: str = "direito"
    characteristics: list[str] = field(default_factory=list)
    technical_level: int = 70
    speed: int = 70
    marking: int = 70
    passing: int = 70
    finishing: int = 70
    creativity: int = 70
    aerial: int = 70
    status: str = "disponível"


@dataclass(frozen=True)
class TacticalProfileRecord:
    team: str
    buildup: str
    pressing: str
    defensive_block: str
    offensive_transition: str
    defensive_transition: str
    attacking_set_pieces: str
    defensive_set_pieces: str
    vulnerabilities: list[str] = field(default_factory=list)

