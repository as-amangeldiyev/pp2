"""The race: traffic, hazards, road events, coins and power-ups."""

import random
from pathlib import Path

import pygame

from ui import WHITE, draw_text, quit_game

WIDTH, HEIGHT = 480, 640
ROAD_LEFT, ROAD_RIGHT = 70, 410
LANES = (127, 240, 353)  # center x of each lane
FINISH = 2000  # meters
NITRO_MS = 4000
POWERUP_TIMEOUT_MS = 5000
POWERUP_BONUS = 50

DIFFICULTIES = {"easy": 4, "normal": 5, "hard": 7}  # starting speed
CAR_COLORS = {"original": None, "red": (255, 90, 90), "blue": (100, 150, 255),
              "green": (100, 230, 120), "yellow": (255, 225, 80)}
COIN_COLORS = {1: (245, 205, 55), 2: (190, 205, 220), 5: (235, 145, 45)}
POWERUP_COLORS = {"nitro": (255, 120, 30), "shield": (70, 170, 255), "repair": (80, 210, 110)}

# Width and height of everything that can appear on the road.
SIZES = {"car": (50, 88), "barrier": (84, 26), "oil": (70, 44), "pothole": (54, 38),
         "moving barrier": (90, 26), "bump": (ROAD_RIGHT - ROAD_LEFT, 18), "strip": (80, 70),
         "coin": (24, 24)}
DEADLY = ("car", "barrier", "moving barrier")


def load_car(filename, rotate=False, color=None):
    image = pygame.image.load(str(Path(__file__).parent / "assets" / filename)).convert_alpha()
    image = image.subsurface(image.get_bounding_rect()).copy()
    image = pygame.transform.smoothscale(image, SIZES["car"])
    if color:
        image = pygame.transform.grayscale(image)
        image.fill(color, special_flags=pygame.BLEND_RGB_MULT)
    return pygame.transform.rotate(image, 180) if rotate else image


def beep(settings, frequency, ms=80):
    """Play a short generated tone, so no sound files are needed."""
    if settings["sound"] and pygame.mixer.get_init():
        half = 44100 // frequency // 2
        wave = (b"\x00\x08" * half + b"\x00\xf8" * half) * (frequency * ms // 1000)
        pygame.mixer.Sound(buffer=wave).play()


def make_item(kind, x):
    """New items start above the screen, so they never appear on the player."""
    rect = pygame.Rect((0, 0), SIZES[kind])
    rect.midbottom = (x, -10)
    return {"kind": kind, "rect": rect, "value": random.choice((1, 1, 1, 2, 2, 5)),
            "dx": random.choice((-2, 2)), "used": False}


def spawn_row(progress):
    """Create one row of items. At least one lane is always safe."""
    if random.random() < 0.2:
        event = random.choice(("moving barrier", "bump", "strip"))
        return [make_item(event, random.choice(LANES) if event == "strip" else WIDTH // 2)]

    lanes = random.sample(LANES, 3)
    # Two blocked lanes become more common closer to the finish.
    blocked = 2 if random.random() < 0.2 + 0.6 * progress else 1
    row = [make_item(random.choice(("car", "car", "barrier", "oil", "pothole")), x)
           for x in lanes[:blocked]]
    if random.random() < 0.7:
        row.append(make_item("coin", lanes[2]))
    return row


def draw_item(screen, item, enemy_image):
    kind, rect = item["kind"], item["rect"]
    if kind == "car":
        screen.blit(enemy_image, rect)
    elif kind == "oil":
        pygame.draw.ellipse(screen, (15, 15, 25), rect)
        pygame.draw.ellipse(screen, (70, 60, 110), rect.inflate(-30, -20))
    elif kind == "pothole":
        pygame.draw.ellipse(screen, (95, 75, 55), rect)
        pygame.draw.ellipse(screen, (30, 25, 22), rect.inflate(-12, -10))
    elif kind == "bump":
        pygame.draw.rect(screen, (225, 190, 50), rect)
        for x in range(rect.left, rect.right, 40):
            pygame.draw.rect(screen, (30, 30, 30), (x, rect.y, 20, rect.height))
    elif kind == "strip":
        pygame.draw.rect(screen, (30, 150, 200), rect, border_radius=6)
        draw_text(screen, "BOOST", 26, rect.center)
    elif kind == "coin":
        pygame.draw.circle(screen, COIN_COLORS[item["value"]], rect.center, 12)
        draw_text(screen, item["value"], 20, rect.center, (40, 38, 30))
    else:  # barriers
        color = (215, 55, 50) if kind == "barrier" else (235, 130, 30)
        pygame.draw.rect(screen, color, rect, border_radius=4)
        pygame.draw.rect(screen, WHITE, rect.inflate(-12, -16))


def play(screen, settings):
    """Run one race and return its result."""
    clock = pygame.time.Clock()
    player_image = load_car("Car.png", color=CAR_COLORS.get(settings["color"]))
    enemy_image = load_car("enemy.png", rotate=True)
    player = player_image.get_rect(midtop=(WIDTH // 2, 510))
    start_speed = DIFFICULTIES.get(settings["difficulty"], 5)

    items = []
    next_row = 0  # pixels left until the next row appears
    coins = coin_points = bonus = 0
    distance = 0
    active = None  # active power-up: "nitro", "shield" or None
    nitro_end = slow_end = slip_end = 0
    powerup = None  # power-up lying on the road
    next_powerup = pygame.time.get_ticks() + 4000

    while True:
        clock.tick(60)
        now = pygame.time.get_ticks()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_game()

        # Speed grows with coins and distance.
        if active == "nitro" and now >= nitro_end:
            active = None
        base_speed = min(12, start_speed + coins // 5 + int(distance // 500))
        speed = base_speed
        if active == "nitro":
            speed += 5
        if now < slow_end:
            speed //= 2
        distance = min(FINISH, distance + speed * 0.05)

        # Oil makes steering weak for a moment.
        steering = 2 if now < slip_end else 6
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player.x -= steering
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player.x += steering
        player.left = max(player.left, ROAD_LEFT + 4)
        player.right = min(player.right, ROAD_RIGHT - 4)

        # Rows come more often as the race goes on.
        next_row -= speed
        if next_row <= 0:
            progress = distance / FINISH
            items += spawn_row(progress)
            next_row = 180 + base_speed * (55 - 15 * progress)

        # Power-ups move slowly and vanish after a timeout.
        if powerup is None and now >= next_powerup:
            rect = pygame.Rect(0, 0, 36, 36)
            rect.midbottom = (random.choice(LANES), 0)
            powerup = {"kind": random.choice(list(POWERUP_COLORS)), "rect": rect,
                       "end": now + POWERUP_TIMEOUT_MS}
        if powerup:
            powerup["rect"].y += 2
            if player.colliderect(powerup["rect"]):
                bonus += POWERUP_BONUS
                beep(settings, 900)
                if powerup["kind"] == "repair":
                    # Remove the closest danger in front of the player.
                    dangers = [i for i in items if i["kind"] in DEADLY + ("oil", "pothole")
                               and i["rect"].top < player.bottom]
                    if dangers:
                        items.remove(max(dangers, key=lambda i: i["rect"].bottom))
                else:
                    # A new power-up replaces the old one.
                    active = powerup["kind"]
                    nitro_end = now + NITRO_MS
            if player.colliderect(powerup["rect"]) or now >= powerup["end"]:
                powerup = None
                next_powerup = now + random.randint(4000, 8000)

        crashed = False
        for item in items[:]:
            kind, rect = item["kind"], item["rect"]
            rect.y += speed
            if kind == "moving barrier":
                rect.x += item["dx"]
                if rect.left <= ROAD_LEFT or rect.right >= ROAD_RIGHT:
                    item["dx"] *= -1
            if rect.top > HEIGHT:
                items.remove(item)
            elif player.colliderect(rect) and not item["used"]:
                item["used"] = True
                if kind == "coin":
                    coins += 1
                    coin_points += item["value"]
                    items.remove(item)
                    beep(settings, 700)
                elif kind == "oil":
                    slip_end = now + 1000
                elif kind in ("pothole", "bump"):
                    slow_end = now + 800
                    beep(settings, 200)
                elif kind == "strip":
                    if active != "shield":
                        active = "nitro"
                        nitro_end = now + NITRO_MS
                        beep(settings, 900)
                elif active == "shield":
                    active = None
                    items.remove(item)
                    beep(settings, 300)
                else:
                    crashed = True

        score = coin_points * 10 + int(distance) + bonus

        # Drawing
        screen.fill((44, 125, 67))
        pygame.draw.rect(screen, (55, 58, 64), (ROAD_LEFT, 0, ROAD_RIGHT - ROAD_LEFT, HEIGHT))
        for x in (ROAD_LEFT, ROAD_RIGHT):
            pygame.draw.line(screen, WHITE, (x, 0), (x, HEIGHT), 5)
        offset = int(distance * 20) % 80
        for x in (183, 297):
            for y in range(offset - 80, HEIGHT, 80):
                pygame.draw.line(screen, (205, 205, 205), (x, y), (x, y + 40), 2)
        for item in items:
            draw_item(screen, item, enemy_image)
        if powerup:
            pygame.draw.rect(screen, POWERUP_COLORS[powerup["kind"]], powerup["rect"], border_radius=8)
            draw_text(screen, powerup["kind"][0].upper(), 32, powerup["rect"].center)
        screen.blit(player_image, player)
        if active == "shield":
            pygame.draw.ellipse(screen, POWERUP_COLORS["shield"], player.inflate(24, 20), 3)

        pygame.draw.rect(screen, (20, 22, 28), (0, 0, WIDTH, 60))
        draw_text(screen, f"Score: {score}", 26, (80, 18))
        draw_text(screen, f"Coins: {coins}", 26, (80, 42))
        draw_text(screen, f"{int(distance)} m  ({FINISH - int(distance)} m left)", 26, (330, 18))
        status = "Power-up: none"
        if active == "nitro":
            status = f"Nitro: {max(0, nitro_end - now) / 1000:.1f}s"
        elif active == "shield":
            status = "Shield: until hit"
        draw_text(screen, status, 26, (330, 42))
        pygame.display.flip()

        if crashed or distance >= FINISH:
            beep(settings, 120 if crashed else 1000, 300)
            return {"score": score, "distance": int(distance), "coins": coins,
                    "finished": not crashed}
