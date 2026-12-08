"""TSIS 4 - Snake. Run this file to start the game."""

import pygame

import db
from config import load_settings, save_settings
from game import HEIGHT, WIDTH, play
from ui import menu, quit_game

# Any other RGB color can be written in settings.json.
COLORS = [[55, 175, 100], [70, 140, 240], [235, 130, 50], [170, 90, 220], [240, 120, 170]]


def settings_screen(screen, settings):
    while True:
        choice, _ = menu(screen, "Settings", ["Snake color:"], [
            f"Grid: {'on' if settings['grid'] else 'off'}",
            f"Sound: {'on' if settings['sound'] else 'off'}",
            "Next color",
            "Save & Back",
        ], color=settings["color"])
        if choice == 0:
            settings["grid"] = not settings["grid"]
        elif choice == 1:
            settings["sound"] = not settings["sound"]
        elif choice == 2:
            index = COLORS.index(settings["color"]) if settings["color"] in COLORS else -1
            settings["color"] = COLORS[(index + 1) % len(COLORS)]
        else:
            save_settings(settings)
            return


def leaderboard_screen(screen):
    scores = db.get_top10()
    if scores is None:
        rows = ["Database is not available"]
    else:
        rows = [("Rank", "Name", "Score", "Level", "Date")]
        for rank, (name, score, level, date) in enumerate(scores, 1):
            rows.append((rank, name, score, level, date.strftime("%d.%m.%Y")))
    menu(screen, "Top 10", rows, ["Back"])


def play_rounds(screen, settings, name):
    """Play until the player chooses to go back to the main menu."""
    while True:
        best = db.get_best(name)
        score, level = play(screen, settings, best)
        saved = db.save_result(name, score, level)
        choice, _ = menu(screen, "Game Over", [
            f"Score: {score}",
            f"Level: {level}",
            f"Personal best: {max(best, score)}",
            "" if saved else "Result was not saved: no database",
        ], ["Retry", "Main Menu"])
        if choice == 1:
            return


def main():
    pygame.mixer.pre_init(44100, -16, 1)
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("TSIS 4 - Snake")
    settings = load_settings()
    db.create_tables()
    name = ""

    while True:
        choice, name = menu(screen, "SNAKE", ["Type your name to play:"],
                            ["Play", "Leaderboard", "Settings", "Quit"], name=name)
        if choice == 0 and name.strip():
            play_rounds(screen, settings, name.strip())
        elif choice == 1:
            leaderboard_screen(screen)
        elif choice == 2:
            settings_screen(screen, settings)
        elif choice == 3:
            quit_game()


if __name__ == "__main__":
    main()
