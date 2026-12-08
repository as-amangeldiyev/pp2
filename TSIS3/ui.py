"""Simple menu screens made with plain Pygame."""

import sys

import pygame

WHITE = (245, 245, 245)
BACKGROUND = (30, 34, 42)
BUTTON = (60, 90, 140)
BUTTON_HOVER = (85, 120, 180)


def draw_text(screen, text, size, center, color=WHITE):
    image = pygame.font.Font(None, size).render(str(text), True, color)
    screen.blit(image, image.get_rect(center=center))


def quit_game():
    pygame.quit()
    sys.exit()


def menu(screen, title, lines, buttons):
    """Show text and buttons, then return the number of the clicked button.

    A line can be a string or a tuple of table columns.
    """
    width, height = screen.get_size()
    clock = pygame.time.Clock()
    top = height - 30 - len(buttons) * 60
    rects = [pygame.Rect(width // 2 - 120, top + i * 60, 240, 46) for i in range(len(buttons))]

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_game()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for number, rect in enumerate(rects):
                    if rect.collidepoint(event.pos):
                        return number

        screen.fill(BACKGROUND)
        draw_text(screen, title, 56, (width // 2, 70))
        for i, line in enumerate(lines):
            columns = line if isinstance(line, tuple) else (line,)
            for j, text in enumerate(columns):
                x = width * (2 * j + 1) // (2 * len(columns))
                draw_text(screen, text, 28, (x, 140 + i * 34))
        for rect, label in zip(rects, buttons):
            hover = rect.collidepoint(pygame.mouse.get_pos())
            pygame.draw.rect(screen, BUTTON_HOVER if hover else BUTTON, rect, border_radius=8)
            draw_text(screen, label, 30, rect.center)
        pygame.display.flip()
        clock.tick(60)


def ask_name(screen, name=""):
    """Let the player type a name. Enter confirms, Escape returns None."""
    width, height = screen.get_size()
    clock = pygame.time.Clock()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_game()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                if event.key == pygame.K_RETURN:
                    if name.strip():
                        return name.strip()
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif event.unicode.isprintable() and len(name) < 12:
                    name += event.unicode

        screen.fill(BACKGROUND)
        draw_text(screen, "Enter your name", 48, (width // 2, 200))
        draw_text(screen, name + "_", 42, (width // 2, 290), (245, 205, 55))
        draw_text(screen, "Enter - start    Esc - back", 26, (width // 2, 370))
        pygame.display.flip()
        clock.tick(60)
