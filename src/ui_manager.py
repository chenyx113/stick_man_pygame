import pygame
from src.config import WIDTH, HEIGHT, BG_COLOR

class UIManager:
    def __init__(self, screen):
        self.screen = screen
        pygame.font.init()
        self.font = pygame.font.SysFont(None, 28)
        self.big_font = pygame.font.SysFont(None, 40)

    def draw_entities(self, entity_manager, stickman):
        # Draw all game entities
        entity_manager.draw_entities(self.screen)
        stickman.draw(self.screen)

    def draw_ui(self, stickman, score, control_mode):
        # UI: score & level
        score_surf = self.font.render(f"Score: {score}", True, (220,220,220))
        self.screen.blit(score_surf, (10, 10))
        level_display = self.font.render(f"Level: {stickman.level}", True, (220,220,220))
        self.screen.blit(level_display, (10, 36))

        # draw health bar
        bar_x, bar_y = 10, 60
        bar_w, bar_h = 160, 16
        pygame.draw.rect(self.screen, (50,50,50), (bar_x, bar_y, bar_w, bar_h))
        hp_ratio = max(0.0, min(1.0, stickman.health / max(1, stickman.max_health)))
        hp_color = (200, 60, 60)
        pygame.draw.rect(self.screen, hp_color, (bar_x, bar_y, int(bar_w * hp_ratio), bar_h))
        hp_text = self.font.render(f"HP: {stickman.health}/{stickman.max_health}", True, (220,220,220))
        self.screen.blit(hp_text, (bar_x + bar_w + 8, bar_y - 2))

        # draw current control mode hint
        mode_surf = self.font.render(f"Mode: {control_mode}", True, (200,200,200))
        self.screen.blit(mode_surf, (WIDTH - mode_surf.get_width() - 10, 10))

        # draw shield timer UI
        shield_left = stickman.shield_time_left()
        if shield_left > 0:
            sh_surf = self.font.render(f"Shield: {shield_left:.1f}s", True, (140,220,255))
            self.screen.blit(sh_surf, (WIDTH - sh_surf.get_width() - 10, 36))

    def draw_game_over(self, score, selected_option=0):
        """Draw game over screen with restart/exit options"""
        self.screen.fill((12, 12, 20))
        go_surf = self.big_font.render("GAME OVER", True, (250, 80, 80))
        score_surf = self.font.render(f"Final Score: {score}", True, (220,220,220))

        # Options
        restart_text = "Restart Game"
        exit_text = "Exit Game"

        restart_color = (255, 255, 255) if selected_option == 0 else (150, 150, 150)
        exit_color = (255, 255, 255) if selected_option == 1 else (150, 150, 150)

        restart_surf = self.font.render(restart_text, True, restart_color)
        exit_surf = self.font.render(exit_text, True, exit_color)

        # Position elements
        center_x = WIDTH // 2
        self.screen.blit(go_surf, (center_x - go_surf.get_width()//2, HEIGHT//2 - 70))
        self.screen.blit(score_surf, (center_x - score_surf.get_width()//2, HEIGHT//2 - 20))

        # Options
        option_y = HEIGHT//2 + 30
        self.screen.blit(restart_surf, (center_x - restart_surf.get_width()//2, option_y))
        self.screen.blit(exit_surf, (center_x - exit_surf.get_width()//2, option_y + 30))

        # Selection indicator
        arrow = ">"
        arrow_surf = self.font.render(arrow, True, (255, 255, 0))
        arrow_x = center_x - 100
        arrow_y = option_y + selected_option * 30
        self.screen.blit(arrow_surf, (arrow_x, arrow_y))

    def clear_screen(self):
        """Fill screen with background color"""
        self.screen.fill(BG_COLOR)