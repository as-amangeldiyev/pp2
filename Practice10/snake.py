"""Grid-based Snake with safe food placement, levels, and increasing speed."""

import random

import pygame


CELL = 24
GRID_WIDTH, GRID_HEIGHT = 25, 25
WIDTH, HEIGHT = GRID_WIDTH * CELL, GRID_HEIGHT * CELL
FOODS_PER_LEVEL = 4


def place_food(snake):
    """Pick an empty grid cell, never placing food on the wall or snake."""
    empty_cells = [
        (x, y)
        for x in range(1, GRID_WIDTH - 1)
        for y in range(1, GRID_HEIGHT - 1)
        if (x, y) not in snake
    ]
    return random.choice(empty_cells) if empty_cells else None


def reset_game():
    """Return a new snake, direction, food, score, and level."""
    snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2), (12, 13), (12, 14)]
    return snake, (0, -1), place_food(snake), 0, 1


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Practice 10 - Snake")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 30)
    title_font = pygame.font.Font(None, 52)

    snake, direction, food, score, level = reset_game()
    next_direction = direction
    move_timer = 0
    game_over = False
    running = True

    while running:
        dt = clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif game_over and event.key == pygame.K_r:
                    snake, direction, food, score, level = reset_game()
                    next_direction = direction
                    move_timer = 0
                    game_over = False
                else:
                    # Block a 180-degree turn into the snake's own body.
                    turns = {
                        pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
                        pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
                        pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
                        pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
                    }
                    requested = turns.get(event.key)
                    if requested and requested != (-direction[0], -direction[1]):
                        next_direction = requested

        if not game_over:
            # Higher levels use a shorter delay between snake moves.
            move_timer += dt
            move_delay = max(65, 150 - (level - 1) * 12)
            if move_timer >= move_delay:
                move_timer = 0
                direction = next_direction
                head_x, head_y = snake[0]
                new_head = (head_x + direction[0], head_y + direction[1])

                # The outside grid cells form a wall; touching one ends the game.
                hit_wall = not (1 <= new_head[0] < GRID_WIDTH - 1 and 1 <= new_head[1] < GRID_HEIGHT - 1)
                eating = new_head == food
                body_to_check = snake if eating else snake[:-1]
                if hit_wall or new_head in body_to_check:
                    game_over = True
                else:
                    snake.insert(0, new_head)
                    if eating:
                        score += 1
                        level = score // FOODS_PER_LEVEL + 1
                        food = place_food(snake)
                        if food is None:  # The board is full, so the player has won.
                            game_over = True
                    else:
                        snake.pop()

        screen.fill((24, 30, 38))
        # Draw the outer wall as blocks, then the food and snake.
        for x in range(GRID_WIDTH):
            pygame.draw.rect(screen, (105, 116, 129), (x * CELL, 0, CELL, CELL))
            pygame.draw.rect(screen, (105, 116, 129), (x * CELL, (GRID_HEIGHT - 1) * CELL, CELL, CELL))
        for y in range(1, GRID_HEIGHT - 1):
            pygame.draw.rect(screen, (105, 116, 129), (0, y * CELL, CELL, CELL))
            pygame.draw.rect(screen, (105, 116, 129), ((GRID_WIDTH - 1) * CELL, y * CELL, CELL, CELL))
        if food is not None:
            pygame.draw.circle(screen, (240, 85, 78), (food[0] * CELL + CELL // 2, food[1] * CELL + CELL // 2), CELL // 3)
        for index, (x, y) in enumerate(snake):
            color = (95, 220, 130) if index == 0 else (55, 175, 100)
            pygame.draw.rect(screen, color, (x * CELL + 2, y * CELL + 2, CELL - 4, CELL - 4), border_radius=5)

        hud = font.render(f"Score: {score}    Level: {level}    (4 foods per level)", True, (245, 245, 245))
        screen.blit(hud, (12, 8))
        if game_over:
            pygame.draw.rect(screen, (20, 23, 30), (110, 255, WIDTH - 220, 130), border_radius=12)
            screen.blit(title_font.render("Game over", True, (255, 255, 255)), (WIDTH // 2 - 112, 270))
            screen.blit(font.render("Press R to restart", True, (255, 255, 255)), (WIDTH // 2 - 95, 330))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
