"""TSIS 3 - Racer. Run this file to start the game."""

import pygame

from persistence import add_score, load_scores, load_settings, save_settings
from racer import CAR_COLORS, DIFFICULTIES, HEIGHT, WIDTH, play
from ui import ask_name, menu, quit_game


def next_item(items, current):
    items = list(items)
    return items[(items.index(current) + 1) % len(items)] if current in items else items[0]


def settings_screen(screen, settings):
    while True:
        choice = menu(screen, "Settings", ["Click to change"], [
            f"Sound: {'on' if settings['sound'] else 'off'}",
            f"Car color: {settings['color']}",
            f"Difficulty: {settings['difficulty']}",
            "Back",
        ])
        if choice == 0:
            settings["sound"] = not settings["sound"]
        elif choice == 1:
            settings["color"] = next_item(CAR_COLORS, settings["color"])
        elif choice == 2:
            settings["difficulty"] = next_item(DIFFICULTIES, settings["difficulty"])
        else:
            return
        save_settings(settings)


def leaderboard_screen(screen):
    rows = [("Rank", "Name", "Score", "Distance")]
    for rank, row in enumerate(load_scores(), 1):
        rows.append((rank, row["name"], row["score"], f"{row['distance']} m"))
    menu(screen, "Top 10", rows, ["Back"])


def race(screen, settings, name):
    """Play until the player chooses to go back to the main menu."""
    while True:
        result = play(screen, settings)
        add_score(name, result["score"], result["distance"])
        title = "FINISH!" if result["finished"] else "GAME OVER"
        choice = menu(screen, title, [
            f"Score: {result['score']}",
            f"Distance: {result['distance']} m",
            f"Coins: {result['coins']}",
        ], ["Retry", "Main Menu"])
        if choice == 1:
            return


def main():
    pygame.mixer.pre_init(44100, -16, 1)
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("TSIS 3 - Racer")
    settings = load_settings()
    name = ""

    while True:
        choice = menu(screen, "RACER", [], ["Play", "Leaderboard", "Settings", "Quit"])
        if choice == 0:
            new_name = ask_name(screen, name)
            if new_name:
                name = new_name
                race(screen, settings, name)
        elif choice == 1:
            leaderboard_screen(screen)
        elif choice == 2:
            settings_screen(screen, settings)
        else:
            quit_game()


if __name__ == "__main__":
    main()
