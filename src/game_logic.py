from src.config import LEVEL_THRESHOLDS, TRIANGLE_BASE_INTERVAL

class GameLogic:
    def __init__(self):
        self.current_level_index = 0
        self.difficulty = 1.0
        self.spawn_timer = 0.0
        self.triangle_timer = 0.0
        self.level_firework_timer = 0.0
        self.show_level = False
        self.running = True
        self.game_over = False

    def update_level(self, score, stickman):
        """Check and handle level progression. Returns True if levelled up."""
        levelled_up = False
        if self.current_level_index < len(LEVEL_THRESHOLDS) and score >= LEVEL_THRESHOLDS[self.current_level_index]:
            # level up
            self.current_level_index += 1
            new_level = self.current_level_index
            stickman.level_up(new_level)
            # increase overall difficulty: more/faster obstacles
            self.difficulty *= 1.35
            levelled_up = True
        return levelled_up

    def get_difficulty(self):
        return self.difficulty

    def get_triangle_interval(self):
        return TRIANGLE_BASE_INTERVAL / self.difficulty

    def should_spawn_star(self, dt, star_interval):
        self.spawn_timer += dt
        if self.spawn_timer >= star_interval:
            self.spawn_timer = 0.0
            return True
        return False

    def should_spawn_triangle(self, dt):
        self.triangle_timer += dt
        if self.triangle_timer >= self.get_triangle_interval():
            self.triangle_timer = 0.0
            return True
        return False

    def set_game_over(self):
        self.game_over = True
        self.running = False

    def is_game_over(self):
        return self.game_over

    def is_running(self):
        return self.running

    def stop_game(self):
        self.running = False

    def reset_game(self):
        """Reset game state for restart"""
        self.current_level_index = 0
        self.difficulty = 1.0
        self.spawn_timer = 0.0
        self.triangle_timer = 0.0
        self.level_firework_timer = 0.0
        self.show_level = False
        self.running = True
        self.game_over = False