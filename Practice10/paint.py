"""A simple mouse-driven paint program with color, shape, and eraser tools."""

import pygame


WIDTH, HEIGHT = 900, 650
TOOLBAR_HEIGHT = 90
CANVAS_RECT = pygame.Rect(0, TOOLBAR_HEIGHT, WIDTH, HEIGHT - TOOLBAR_HEIGHT)
COLORS = [
    (25, 25, 30), (220, 55, 55), (45, 115, 220), (35, 165, 90),
    (245, 190, 35), (155, 75, 190), (240, 110, 45), (255, 255, 255),
]
TOOLS = ("Pencil", "Rectangle", "Circle", "Eraser")


def shape_rect(start, end):
    """Create a rectangle from two corners, regardless of drag direction."""
    rect = pygame.Rect(start, (end[0] - start[0], end[1] - start[1]))
    rect.normalize()
    return rect


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Practice 10 - Paint")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 24)
    canvas = pygame.Surface(CANVAS_RECT.size)
    canvas.fill((255, 255, 255))

    # Buttons in the toolbar let the user choose a drawing mode and color.
    tool_buttons = [(name, pygame.Rect(14 + i * 112, 48, 102, 30)) for i, name in enumerate(TOOLS)]
    color_buttons = [(color, pygame.Rect(490 + i * 43, 12, 32, 26)) for i, color in enumerate(COLORS)]
    tool = "Pencil"
    color = COLORS[0]
    brush_size = 5
    drawing = False
    start = previous = None
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    # Number keys change brush width for pencil and eraser.
                    brush_size = {pygame.K_1: 3, pygame.K_2: 7, pygame.K_3: 14}[event.key]
                elif event.key == pygame.K_c:
                    canvas.fill((255, 255, 255))
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if event.pos[1] < TOOLBAR_HEIGHT:
                    for name, button in tool_buttons:
                        if button.collidepoint(event.pos):
                            tool = name
                    for chosen_color, button in color_buttons:
                        if button.collidepoint(event.pos):
                            color = chosen_color
                elif CANVAS_RECT.collidepoint(event.pos):
                    # Convert window coordinates to coordinates on the canvas surface.
                    start = previous = (event.pos[0], event.pos[1] - TOOLBAR_HEIGHT)
                    drawing = True
                    if tool in ("Pencil", "Eraser"):
                        stroke = (255, 255, 255) if tool == "Eraser" else color
                        pygame.draw.circle(canvas, stroke, start, brush_size // 2)
            elif event.type == pygame.MOUSEMOTION and drawing and tool in ("Pencil", "Eraser"):
                position = (event.pos[0], event.pos[1] - TOOLBAR_HEIGHT)
                stroke = (255, 255, 255) if tool == "Eraser" else color
                pygame.draw.line(canvas, stroke, previous, position, brush_size)
                pygame.draw.circle(canvas, stroke, position, brush_size // 2)
                previous = position
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and drawing:
                end = (max(0, min(WIDTH - 1, event.pos[0])),
                       max(0, min(CANVAS_RECT.height - 1, event.pos[1] - TOOLBAR_HEIGHT)))
                if tool == "Rectangle":
                    pygame.draw.rect(canvas, color, shape_rect(start, end), width=brush_size)
                elif tool == "Circle":
                    # Drag distance from the start point sets the circle radius.
                    radius = int(((end[0] - start[0]) ** 2 + (end[1] - start[1]) ** 2) ** 0.5)
                    pygame.draw.circle(canvas, color, start, radius, width=brush_size)
                drawing = False

        screen.fill((232, 235, 240))
        pygame.draw.rect(screen, (248, 249, 251), (0, 0, WIDTH, TOOLBAR_HEIGHT))
        for name, button in tool_buttons:
            fill = (190, 210, 245) if name == tool else (225, 228, 234)
            pygame.draw.rect(screen, fill, button, border_radius=5)
            screen.blit(font.render(name, True, (30, 32, 38)), (button.x + 8, button.y + 8))
        for selected_color, button in color_buttons:
            pygame.draw.rect(screen, selected_color, button)
            pygame.draw.rect(screen, (35, 38, 44), button, 1)
            if selected_color == color:
                pygame.draw.rect(screen, (30, 30, 30), button.inflate(4, 4), 2)
        screen.blit(font.render("Colors", True, (35, 37, 43)), (490, 52))
        screen.blit(font.render("Brush: 1 / 2 / 3     Clear: C", True, (35, 37, 43)), (635, 52))
        screen.blit(canvas, CANVAS_RECT.topleft)

        # Show a temporary outline while dragging a geometric shape.
        if drawing and tool in ("Rectangle", "Circle"):
            end = (max(0, min(WIDTH - 1, pygame.mouse.get_pos()[0])),
                   max(0, min(CANVAS_RECT.height - 1, pygame.mouse.get_pos()[1] - TOOLBAR_HEIGHT)))
            if tool == "Rectangle":
                pygame.draw.rect(screen, color, shape_rect(start, end).move(0, TOOLBAR_HEIGHT), width=brush_size)
            else:
                radius = int(((end[0] - start[0]) ** 2 + (end[1] - start[1]) ** 2) ** 0.5)
                pygame.draw.circle(screen, color, (start[0], start[1] + TOOLBAR_HEIGHT), radius, width=brush_size)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
