import json
import os
from pathlib import Path

FOLDER = Path(__file__).parent

# The password is kept in db_password.txt, which is not uploaded to GitHub.
PASSWORD_FILE = FOLDER / "db_password.txt"
file_password = PASSWORD_FILE.read_text().strip() if PASSWORD_FILE.exists() else ""

DB_CONFIG = {
    "host": os.getenv("SNAKE_DB_HOST", "localhost"),
    "port": int(os.getenv("SNAKE_DB_PORT", "5432")),
    "dbname": os.getenv("SNAKE_DB_NAME", "snake"),
    "user": os.getenv("SNAKE_DB_USER", "postgres"),
    "password": os.getenv("SNAKE_DB_PASSWORD", file_password),
}

SETTINGS_FILE = FOLDER / "settings.json"
DEFAULTS = {"color": [55, 175, 100], "grid": False, "sound": True}


def load_settings():
    try:
        return DEFAULTS | json.loads(SETTINGS_FILE.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return dict(DEFAULTS)


def save_settings(settings):
    SETTINGS_FILE.write_text(json.dumps(settings, indent=2))
