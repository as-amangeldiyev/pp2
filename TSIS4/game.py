"""Snake gameplay: food, poison, power-ups and obstacles."""

import random

import pygame

from ui import WHITE, draw_text, quit_game

CELL = 24
GRID = 25
WIDTH = HEIGHT = GRID * CELL
FOODS_PER_LEVEL = 4
FOOD_MS = 7000
POWERUP_MS = 8000  # time on the field
EFFECT_MS = 5000  # duration of speed and slow
FOOD_COLORS = {1: (240, 85, 78), 2: (245, 165, 55), 3: (240, 220, 75)}
POISON_COLOR = (120, 10, 20)
POWERUP_COLORS = {"speed": (255, 120, 30), "slow": (90, 150, 255), "shield": (80, 220, 220)}
WALL = (105, 116, 129)
INSIDE = {(x, y) for x in range(1, GRID - 1) for y in range(1, GRID - 1)}
TURNS = {
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
}


def beep(settings, frequency, ms=80):
    """Play a short generated tone, so no sound files are needed."""
    if settings["sound"] and pygame.mixer.get_init():
        half = 44100 // frequency // 2
        wave = (b"\x00\x08" * half + b"\x00\xf8" * half) * (frequency * ms // 1000)
        pygame.mixer.Sound(buffer=wave).play()


def all_reachable(start, blocks):
    """Check that the snake can get from start to every cell without a block."""
    seen, queue = {start}, [start]
    while queue:
        x, y = queue.pop()
        for cell in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if cell in INSIDE and cell not in blocks and cell not in seen:
                seen.add(cell)
                queue.append(cell)
    return len(seen) == len(INSIDE) - len(blocks)


def make_obstacles(level, snake, taken):
    """Place random blocks from level 3, not near the head and never trapping the snake."""
    if level < 3:
        return set()
    head_x, head_y = snake[0]
    cells = [(x, y) for x, y in INSIDE - set(snake) - taken
             if abs(x - head_x) + abs(y - head_y) > 4]
    count = min(level * 2, 20, len(cells))
    for _ in range(100):
        blocks = set(random.sample(cells, count))
        if all_reachable(snake[0], blocks):
            return blocks
    return set()


def play(screen, settings, best):
    """Run one game and return (score, level)."""
    clock = pygame.time.Clock()
    snake = [(12, 12), (12, 13), (12, 14)]
    direction = next_direction = (0, -1)
    score, level, foods_eaten = 0, 1, 0
    obstacles = set()
    food = poison = powerup = None  # each one is (cell, value, end time)
    effect, effect_end = None, 0  # "speed" or "slow"
    shield = False
    now = pygame.time.get_ticks()
    last_move = now
    next_powerup = now + 5000

    def taken_cells():
        return {item[0] for item in (food, poison, powerup) if item}

    def free_cell():
        cells = list(INSIDE - set(snake) - obstacles - taken_cells())
        return random.choice(cells) if cells else None

    while True:
        clock.tick(60)
        now = pygame.time.get_ticks()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_game()
            if event.type == pygame.KEYDOWN and event.key in TURNS:
                turn = TURNS[event.key]
                if turn != (-direction[0], -direction[1]):  # no 180-degree turns
                    next_direction = turn

        # Remove old items and add new ones.
        if poison and now >= poison[2]:
            poison = None
        if powerup and now >= powerup[2]:
            powerup = None
            next_powerup = now + 5000
        if food is None or now >= food[2]:
            food = None
            cell = free_cell()
            if cell is None:  # the board is full
                return score, level
            food = (cell, random.choice((1, 1, 2, 3)), now + FOOD_MS)
            cell = free_cell()
            if poison is None and cell and random.random() < 0.4:
                poison = (cell, "poison", now + FOOD_MS)
        if powerup is None and now >= next_powerup:
            cell = free_cell()
            if cell:
                powerup = (cell, random.choice(list(POWERUP_COLORS)), now + POWERUP_MS)
        if now >= effect_end:
            effect = None

        delay = max(65, 150 - (level - 1) * 12)
        if effect == "speed":
            delay *= 0.6
        elif effect == "slow":
            delay *= 1.6

        game_over = False
        if now - last_move >= delay:
            last_move = now
            direction = next_direction
            head = (snake[0][0] + direction[0], snake[0][1] + direction[1])
            eating = head == food[0]
            body = snake if eating else snake[:-1]
            if head not in INSIDE or head in obstacles or head in body:
                if shield:
                    # Pass through the body or a block; a wall moves us to the other side.
                    shield = False
                    beep(settings, 300)
                    head = ((head[0] - 1) % (GRID - 2) + 1, (head[1] - 1) % (GRID - 2) + 1)
                    eating = head == food[0]
                else:
                    game_over = True

            if not game_over:
                snake.insert(0, head)
                if eating:
                    beep(settings, 700)
                    score += food[1]
                    food = None
                    foods_eaten += 1
                    if foods_eaten % FOODS_PER_LEVEL == 0:
                        level += 1
                        obstacles = make_obstacles(level, snake, taken_cells())
                else:
                    snake.pop()
                if poison and head == poison[0]:
                    beep(settings, 200)
                    poison = None
                    del snake[-2:]
                    game_over = len(snake) <= 1
                if powerup and head == powerup[0]:
                    beep(settings, 900)
                    if powerup[1] == "shield":
                        shield = True
                    else:
                        effect, effect_end = powerup[1], now + EFFECT_MS
                    powerup = None
                    next_powerup = now + 5000

        # Drawing
        screen.fill(WALL)
        pygame.draw.rect(screen, (24, 30, 38), (CELL, CELL, WIDTH - 2 * CELL, HEIGHT - 2 * CELL))
        if settings["grid"]:
            for i in range(CELL, WIDTH, CELL):
                pygame.draw.line(screen, (45, 53, 64), (i, CELL), (i, HEIGHT - CELL))
                pygame.draw.line(screen, (45, 53, 64), (CELL, i), (WIDTH - CELL, i))
        for x, y in obstacles:
            pygame.draw.rect(screen, WALL, (x * CELL, y * CELL, CELL, CELL))
        for item in (food, poison, powerup):
            if item:
                (x, y), value, _end = item
                center = (x * CELL + CELL // 2, y * CELL + CELL // 2)
                if item is powerup:
                    pygame.draw.rect(screen, POWERUP_COLORS[value], (x * CELL, y * CELL, CELL, CELL))
                    label = {"speed": "+", "slow": "-", "shield": "S"}[value]
                    draw_text(screen, label, 28, center, (20, 20, 20))
                elif item is poison:
                    pygame.draw.circle(screen, POISON_COLOR, center, CELL // 2 - 2)
                else:
                    pygame.draw.circle(screen, FOOD_COLORS[value], center, CELL // 2 - 2)
                    draw_text(screen, value, 22, center, (35, 30, 25))
        for index, (x, y) in enumerate(snake):
            color = settings["color"]
            if index == 0:  # lighter head
                color = [min(255, part + 50) for part in color]
            pygame.draw.rect(screen, color, (x * CELL + 2, y * CELL + 2, CELL - 4, CELL - 4), border_radius=5)

        draw_text(screen, f"Score: {score}    Level: {level}    Best: {max(best, score)}", 26, (WIDTH // 2, 12))
        status = []
        if effect:
            status.append(f"{effect}: {(effect_end - now) / 1000:.1f}s")
        if shield:
            status.append("shield: ready")
        draw_text(screen, "    ".join(status), 26, (WIDTH // 2, HEIGHT - 12), WHITE)
        pygame.display.flip()

        if game_over:
            beep(settings, 120, 300)
            return score, level
