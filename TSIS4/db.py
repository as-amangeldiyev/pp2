"""PostgreSQL leaderboard. Create the database once with: createdb -U postgres snake"""

import psycopg2

from config import DB_CONFIG

SCHEMA = """
CREATE TABLE IF NOT EXISTS players (
    id       SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL
);
CREATE TABLE IF NOT EXISTS game_sessions (
    id            SERIAL PRIMARY KEY,
    player_id     INTEGER REFERENCES players(id),
    score         INTEGER   NOT NULL,
    level_reached INTEGER   NOT NULL,
    played_at     TIMESTAMP DEFAULT NOW()
);
"""


def run(query, values=(), fetch=False):
    """Run one query. Return None if the database is not available."""
    conn = None
    try:
        conn = psycopg2.connect(**DB_CONFIG, connect_timeout=3)
        with conn, conn.cursor() as cursor:
            cursor.execute(query, values)
            return cursor.fetchall() if fetch else True
    except psycopg2.Error as error:
        print("Database error:", error)
        return None
    finally:
        if conn:
            conn.close()


def create_tables():
    return run(SCHEMA)


def save_result(username, score, level):
    run("INSERT INTO players (username) VALUES (%s) ON CONFLICT (username) DO NOTHING", (username,))
    return run("""INSERT INTO game_sessions (player_id, score, level_reached)
                  SELECT id, %s, %s FROM players WHERE username = %s""", (score, level, username))


def get_best(username):
    rows = run("""SELECT COALESCE(MAX(score), 0) FROM game_sessions
                  JOIN players ON players.id = player_id WHERE username = %s""", (username,), True)
    return rows[0][0] if rows else 0


def get_top10():
    return run("""SELECT username, score, level_reached, played_at FROM game_sessions
                  JOIN players ON players.id = player_id
                  ORDER BY score DESC, played_at LIMIT 10""", fetch=True)
