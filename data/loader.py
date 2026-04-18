"""
Datan lataus JSON-tiedostoista.
"""

import json
from pathlib import Path

_DATA = Path(__file__).parent

def load_teams() -> list[dict]:
    path = _DATA / "teams.json"
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_teams(teams: list[dict]) -> None:
    with open(_DATA / "teams.json", "w", encoding="utf-8") as f:
        json.dump(teams, f, indent=2, ensure_ascii=False)


def load_matches() -> list[dict]:
    path = _DATA / "matches.json"
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_matches(matches: list[dict]) -> None:
    with open(_DATA / "matches.json", "w", encoding="utf-8") as f:
        json.dump(matches, f, indent=2, ensure_ascii=False)


def load_bets() -> list[dict]:
    path = _DATA / "bets.json"
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_bets(bets: list[dict]) -> None:
    with open(_DATA / "bets.json", "w", encoding="utf-8") as f:
        json.dump(bets, f, indent=2, ensure_ascii=False)
