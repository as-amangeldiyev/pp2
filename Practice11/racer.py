"""A small top-down racer with traffic to dodge and coins to collect."""

import random
from pathlib import Path

import pygame


WIDTH, HEIGHT = 480, 640
ROAD_LEFT, ROAD_RIGHT = 70, 410
FPS = 60
WHITE = (245, 245, 245)
ROAD = (55, 58, 64)
COINS_PER_SPEED_UP = 5
COIN_COLORS = {1: (245, 205, 55), 2: (190, 205, 220), 5: (235, 145, 45)}


def load_car(filename, size, rotate=False):
    """Load a car PNG, crop transparent padding, and scale it for the game."""
    image_path = Path(__file__).parent / "images" / filename
    image = pygame.image.load(str(image_path)).convert_alpha()
    image = image.subsurface(image.get_bounding_rect()).copy()
    image = pygame.transform.smoothscale(image, size)
    if rotate:
        image = pygame.transform.rotate(image, 180)
    return image


def new_coin(enemies, coins):
    """Choose a safe lane and give the new coin a random point value."""
    possible_coins = [pygame.Rect(x - 12, -30, 24, 24) for x in (145, 240, 335)]
    safe_coins = [
        coin for coin in possible_coins
        if not any(coin.colliderect(enemy) for enemy, _image in enemies)
        and not any(coin.colliderect(existing_coin) for existing_coin, _value in coins)
    ]
    if not safe_coins:
        return None
    # Higher-value coins are less common than one-point coins.
    return random.choice(safe_coins), random.choice((1, 1, 1, 2, 2, 5))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Practice 11 - Racer")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 30)
    coin_font = pygame.font.Font(None, 18)
    title_font = pygame.font.Font(None, 58)

    # The supplied image files are used for the player and oncoming traffic.
    player_image = load_car("Car.png", (50, 88))
    enemy_image = load_car("enemy.png", (50, 88), rotate=True)
    player = player_image.get_rect(topleft=(215, 510))
    enemies = []
    coins = []
    score = 0
    coins_collected = 0
    enemy_speed = 5
    spawn_timer = 0
    coin_timer = 0
    game_over = False
    running = True

    while running:
        dt = clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            elif game_over and event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                # Reset the round while keeping the same game window open.
                player = player_image.get_rect(topleft=(215, 510))
                enemies.clear()
                coins.clear()
                score, coins_collected, enemy_speed = 0, 0, 5
                spawn_timer = coin_timer = 0
                game_over = False

        if not game_over:
            keys = pygame.key.get_pressed()
            if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and player.left > ROAD_LEFT + 8:
                player.x -= 6
            if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and player.right < ROAD_RIGHT - 8:
                player.x += 6

            # Timers make traffic and coins appear at random intervals.
            spawn_timer += dt
            coin_timer += dt
            if spawn_timer >= random.randint(650, 1050):
                # Avoid placing a newly appearing car on top of a coin or car.
                possible_enemies = [enemy_image.get_rect(topleft=(x, -100)) for x in (110, 200, 290, 350)]
                safe_enemies = [
                    enemy for enemy in possible_enemies
                    if not any(enemy.colliderect(coin) for coin, _value in coins)
                    and not any(enemy.colliderect(other) for other, _image in enemies)
                ]
                if safe_enemies:
                    enemies.append((random.choice(safe_enemies), enemy_image))
                spawn_timer = 0
            if coin_timer >= random.randint(800, 1500):
                coin = new_coin(enemies, coins)
                if coin is not None:
                    coins.append(coin)
                coin_timer = 0

            # Enemy traffic gets faster each time the player reaches the coin target.
            for enemy, _image in enemies:
                enemy.y += enemy_speed
            enemies = [(enemy, image) for enemy, image in enemies if enemy.top < HEIGHT]
            for coin, _value in coins:
                # Keep coins moving with traffic so faster cars do not catch them.
                coin.y += enemy_speed
            coins = [(coin, value) for coin, value in coins if coin.top < HEIGHT]

            # Coins disappear on contact and increase the counter.
            kept_coins = []
            for coin, value in coins:
                if player.colliderect(coin):
                    score += value
                    coins_collected += 1
                else:
                    kept_coins.append((coin, value))
            coins = kept_coins
            if any(player.colliderect(enemy) for enemy, _image in enemies):
                game_over = True
            enemy_speed = min(12, 5 + coins_collected // COINS_PER_SPEED_UP)

        # Keep the road plain: grass, one asphalt strip, and white edge lines.
        screen.fill((44, 125, 67))
        pygame.draw.rect(screen, ROAD, (ROAD_LEFT, 0, ROAD_RIGHT - ROAD_LEFT, HEIGHT))
        pygame.draw.line(screen, WHITE, (ROAD_LEFT, 0), (ROAD_LEFT, HEIGHT), 5)
        pygame.draw.line(screen, WHITE, (ROAD_RIGHT, 0), (ROAD_RIGHT, HEIGHT), 5)
        road_width = ROAD_RIGHT - ROAD_LEFT
        for third in (1, 2):
            lane_x = ROAD_LEFT + road_width * third // 3
            pygame.draw.line(screen, (205, 205, 205), (lane_x, 0), (lane_x, HEIGHT), 2)
        for enemy, image in enemies:
            screen.blit(image, enemy)
        for coin, value in coins:
            pygame.draw.circle(screen, COIN_COLORS[value], coin.center, 12)
            pygame.draw.circle(screen, (255, 235, 150), coin.center, 7, 2)
            screen.blit(coin_font.render(str(value), True, (40, 38, 30)), (coin.x + 8, coin.y + 6))
        screen.blit(player_image, player)
        screen.blit(font.render(f"Coins: {coins_collected}", True, WHITE), (WIDTH - 135, 16))
        screen.blit(font.render(f"Points: {score}", True, WHITE), (WIDTH - 135, 42))
        screen.blit(font.render("Move: arrows or A / D", True, WHITE), (12, 12))
        screen.blit(font.render(f"Enemy speed: {enemy_speed}", True, WHITE), (12, 42))

        if game_over:
            pygame.draw.rect(screen, (20, 22, 28), (55, 240, WIDTH - 110, 150), border_radius=12)
            screen.blit(title_font.render("CRASH!", True, WHITE), (150, 260))
            screen.blit(font.render("Press R to race again", True, WHITE), (130, 326))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
