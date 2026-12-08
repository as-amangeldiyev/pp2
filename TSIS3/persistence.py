"""Save and load settings and the leaderboard as JSON files."""

import json
from pathlib import Path

FOLDER = Path(__file__).parent
SETTINGS_FILE = FOLDER / "settings.json"
LEADERBOARD_FILE = FOLDER / "leaderboard.json"
DEFAULTS = {"sound": True, "color": "original", "difficulty": "normal"}


def load(path, default):
    try:
        return json.loads(path.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def load_settings():
    return DEFAULTS | load(SETTINGS_FILE, {})


def save_settings(settings):
    SETTINGS_FILE.write_text(json.dumps(settings, indent=2))


def load_scores():
    return load(LEADERBOARD_FILE, [])


def add_score(name, score, distance):
    """Add a result and keep only the ten best."""
    scores = load_scores()
    scores.append({"name": name, "score": score, "distance": distance})
    scores.sort(key=lambda row: row["score"], reverse=True)
    LEADERBOARD_FILE.write_text(json.dumps(scores[:10], indent=2))
