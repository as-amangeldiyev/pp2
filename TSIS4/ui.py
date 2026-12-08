"""Simple menu screens made with plain Pygame."""

import sys

import pygame

WHITE = (245, 245, 245)
BACKGROUND = (24, 30, 38)
BUTTON = (50, 110, 80)
BUTTON_HOVER = (70, 145, 105)


def draw_text(screen, text, size, center, color=WHITE):
    image = pygame.font.Font(None, size).render(str(text), True, color)
    screen.blit(image, image.get_rect(center=center))


def quit_game():
    pygame.quit()
    sys.exit()


def menu(screen, title, lines, buttons, name=None, color=None):
    """Show text and buttons, then return (clicked button number, name).

    A line can be a string or a tuple of table columns.
    If name is given, the player can type in it. If color is given, it is previewed.
    """
    width, height = screen.get_size()
    clock = pygame.time.Clock()
    top = height - 20 - len(buttons) * 60
    rects = [pygame.Rect(width // 2 - 120, top + i * 60, 240, 46) for i in range(len(buttons))]

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_game()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for number, rect in enumerate(rects):
                    if rect.collidepoint(event.pos):
                        return number, name
            if event.type == pygame.KEYDOWN and name is not None:
                if event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif event.unicode.isprintable() and len(name) < 12:
                    name += event.unicode

        screen.fill(BACKGROUND)
        draw_text(screen, title, 56, (width // 2, 60))
        for i, line in enumerate(lines):
            columns = line if isinstance(line, tuple) else (line,)
            for j, text in enumerate(columns):
                x = width * (2 * j + 1) // (2 * len(columns))
                draw_text(screen, text, 28, (x, 130 + i * 34))
        if name is not None:
            draw_text(screen, name + "_", 42, (width // 2, 190), (245, 205, 55))
        if color is not None:
            pygame.draw.rect(screen, color, (width // 2 - 60, 180, 120, 40), border_radius=8)
        for rect, label in zip(rects, buttons):
            hover = rect.collidepoint(pygame.mouse.get_pos())
            pygame.draw.rect(screen, BUTTON_HOVER if hover else BUTTON, rect, border_radius=8)
            draw_text(screen, label, 30, rect.center)
        pygame.display.flip()
        clock.tick(60)
