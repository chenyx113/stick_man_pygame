import pygame
import logging
import math

logger = logging.getLogger("controls")

def show_control_selection(screen):
    """
    Display a menu to select control mode (keyboard or mouse).
    Returns the selected mode as a string.
    """
    font = pygame.font.Font(None, 36)
    clock = pygame.time.Clock()
    options = ["Keyboard", "Mouse"]
    selected = 0

    while True:
        screen.fill((0, 0, 0))  # Clear screen with black
        for i, option in enumerate(options):
            color = (255, 255, 255) if i == selected else (100, 100, 100)
            text = font.render(option, True, color)
            screen.blit(text, (screen.get_width() // 2 - text.get_width() // 2,
                               screen.get_height() // 2 - 50 + i * 50))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(options)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(options)
                elif event.key == pygame.K_RETURN:
                    return options[selected].lower()

        clock.tick(30)

def handle_movement(stickman, dt, mode='keyboard'):
    """
    mode: 'keyboard' or 'mouse'
    keyboard: move with arrow keys (dt-based)
    mouse: move toward mouse position; speed governed by stickman.speed
    """
    dx = dy = 0.0
    amount = getattr(stickman, "speed", 140) * dt

    if mode == 'keyboard':
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            dx = -amount
        if keys[pygame.K_RIGHT]:
            dx = amount
        if keys[pygame.K_UP]:
            dy = -amount
        if keys[pygame.K_DOWN]:
            dy = amount
    elif mode == 'mouse':
        mx, my = pygame.mouse.get_pos()
        vx = mx - stickman.x
        vy = my - stickman.y
        dist = math.hypot(vx, vy)
        if dist > 1e-3:
            move = min(amount, dist)
            dx = vx / dist * move
            dy = vy / dist * move

    # apply movement to the stickman
    if hasattr(stickman, 'x') and hasattr(stickman, 'y'):
        stickman.x += dx
        stickman.y += dy
    elif hasattr(stickman, 'rect'):
        stickman.rect.x += dx
        stickman.rect.y += dy