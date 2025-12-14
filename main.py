import pygame
import sys
import logging
import random
import math
from src.stickman import Stickman
from src.controls import handle_movement, show_control_selection
from src.config import WIDTH, HEIGHT, BG_COLOR, FPS, STAR_BASE_INTERVAL
from src.entity_manager import EntityManager
from src.collision_manager import CollisionManager
from src.game_logic import GameLogic
from src.ui_manager import UIManager

# logging configuration (INFO)
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')
logging.disable(logging.DEBUG)
logger = logging.getLogger("main")

pygame.init()
logger.info("pygame initialized: %s", pygame.get_init())

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Stickman Game")
logger.info("display created: %s", screen)

clock = pygame.time.Clock()

stickman = Stickman(WIDTH // 2, HEIGHT // 2, scale=1.0, color=(240,240,240))

# Initialize managers
entity_manager = EntityManager()
ui_manager = UIManager(screen)
game_logic = GameLogic()
collision_manager = CollisionManager(entity_manager, ui_manager)

# Initialize score
score = 0

# Shooting system variables
shoot_cooldown = 0.0
shoot_rate = 0.15  # seconds between shots

# Show control selection menu
control_mode = show_control_selection(screen)

# Main game loop with restart capability
game_restart = True
while game_restart:
    # Reset game state for new game or restart
    game_logic.reset_game()
    entity_manager.reset()
    stickman.x = WIDTH // 2
    stickman.y = HEIGHT // 2
    stickman.health = stickman.max_health
    stickman.level = 0
    stickman.scale = 1.0
    stickman.speed = 140
    stickman._shield_time = 0.0
    score = 0
    shoot_cooldown = 0.0

    # Game loop
    while game_logic.is_running():
        dt = clock.tick(FPS) / 1000.0

        # update shield timer at the start of each frame so it takes effect before collisions
        stickman.update_shield(dt)

        # Event handling
        for evt in pygame.event.get():
            if evt.type == pygame.QUIT:
                game_logic.stop_game()
            elif evt.type == pygame.KEYDOWN:
                # Ctrl+M to enable mouse mode, Ctrl+K to enable keyboard mode
                if evt.key == pygame.K_m and (evt.mod & pygame.KMOD_CTRL):
                    control_mode = 'mouse'
                elif evt.key == pygame.K_k and (evt.mod & pygame.KMOD_CTRL):
                    control_mode = 'keyboard'
                elif evt.key == pygame.K_ESCAPE:
                    game_logic.stop_game()
                elif evt.key == pygame.K_SPACE:
                    # Explosion action: consume score and clear nearby stars/triangles, activate 3s shield
                    score, _ = collision_manager.handle_explosion(stickman, score)

        # Continuous shooting with A key
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a]:
            shoot_cooldown -= dt
            if shoot_cooldown <= 0:
                # Get bullet count based on level (1 bullet at level 1, increases with level)
                bullet_count = max(1, game_logic.current_level_index + 1)
                entity_manager.shoot_bullet(stickman.x, stickman.y, bullet_count)
                shoot_cooldown = shoot_rate

        # Clear screen
        ui_manager.clear_screen()

        # Movement handling
        prev_x, prev_y = stickman.x, stickman.y
        handle_movement(stickman, dt, control_mode)
        dx = stickman.x - prev_x
        dy = stickman.y - prev_y
        stickman.update(dt, dx, dy)

        # Boundary limits
        margin = stickman.collision_radius()
        stickman.x = max(margin, min(WIDTH - margin, stickman.x))
        stickman.y = max(margin, min(HEIGHT - margin, stickman.y))

        # Spawn entities
        if game_logic.should_spawn_star(dt, STAR_BASE_INTERVAL / game_logic.get_difficulty()):
            entity_manager.spawn_star()

        if game_logic.should_spawn_triangle(dt):
            entity_manager.spawn_triangle(game_logic.get_difficulty())

        # Update entities
        entity_manager.update(dt)

        # Check collisions
        score, game_over = collision_manager.check_collisions(stickman, score)
        if game_over:
            game_logic.set_game_over()
            break

        # Level-up check
        if game_logic.update_level(score, stickman):
            # Trigger fireworks for level up
            entity_manager.add_fireworks(stickman.x, stickman.y - 30, 40)
            entity_manager.add_pop_text(f"Level {stickman.level}!", stickman.x, stickman.y - 60, (255,215,0))

        # Draw everything
        ui_manager.draw_entities(entity_manager, stickman)
        ui_manager.draw_ui(stickman, score, control_mode)

        pygame.display.flip()

    # If the player died, show a Game Over screen with restart/exit options
    if game_logic.is_game_over() or stickman.health <= 0:
        selected_option = 0  # 0 = Restart, 1 = Exit
        go_running = True
        while go_running:
            for evt in pygame.event.get():
                if evt.type == pygame.QUIT:
                    go_running = False
                    game_restart = False
                elif evt.type == pygame.KEYDOWN:
                    if evt.key == pygame.K_UP:
                        selected_option = 0
                    elif evt.key == pygame.K_DOWN:
                        selected_option = 1
                    elif evt.key == pygame.K_RETURN or evt.key == pygame.K_SPACE:
                        if selected_option == 0:  # Restart
                            go_running = False  # Exit game over screen, restart game
                        else:  # Exit
                            go_running = False
                            game_restart = False  # Exit entire game

            ui_manager.draw_game_over(score, selected_option)
            pygame.display.flip()
            clock.tick(30)

logger.info("main loop exited")
pygame.quit()
sys.exit()