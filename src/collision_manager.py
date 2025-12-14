import math
import random
from src.config import EXPLOSION_RADIUS

class CollisionManager:
    def __init__(self, entity_manager, ui_manager):
        self.entity_manager = entity_manager
        self.ui_manager = ui_manager

    def check_collisions(self, stickman, score):
        """
        Check all collisions and return updated score and game state.
        Returns: (updated_score, game_over_flag)
        """
        game_over = False
        
        # collision detection: stars
        for s in self.entity_manager.get_stars():
            dist = math.hypot(s.x - stickman.x, s.y - stickman.y)
            if dist < (s.radius + stickman.collision_radius()):
                self.entity_manager.stars.remove(s)
                score += 1
                text = random.choice(["good", "great", "nice", "yay"])
                color = (random.randint(180,255), random.randint(120,255), random.randint(60,255))
                self.entity_manager.add_pop_text(text, s.x, s.y, color)

        # collision detection: triangle obstacles (using bounding circle approximation)
        for t in self.entity_manager.get_triangles():
            dist = math.hypot(t.x - stickman.x, t.y - stickman.y)
            if dist < (t.bounding_radius() + stickman.collision_radius()):
                # remove obstacle and apply damage (instead of score penalty)
                self.entity_manager.triangles.remove(t)
                if stickman.is_shielded():
                    # shield blocks damage
                    self.entity_manager.add_pop_text("Blocked!", stickman.x, stickman.y, (120,200,255))
                    self.entity_manager.add_fireworks(stickman.x, stickman.y, 6)
                else:
                    died = stickman.take_damage(1)
                    self.entity_manager.add_pop_text("-1 HP", stickman.x, stickman.y, (255,80,60))
                    # small hit effect
                    self.entity_manager.add_fireworks(stickman.x, stickman.y, 8)
                    if died:
                        game_over = True
                        
        # collision detection: bullets with triangles
        for b in self.entity_manager.get_bullets():
            for t in self.entity_manager.get_triangles():
                dist = math.hypot(b.x - t.x, b.y - t.y)
                if dist < (b.radius + t.bounding_radius()):
                    # Remove both bullet and triangle
                    if b in self.entity_manager.bullets:
                        self.entity_manager.bullets.remove(b)
                    if t in self.entity_manager.triangles:
                        self.entity_manager.triangles.remove(t)
                    # Add visual effect
                    self.entity_manager.add_fireworks(t.x, t.y, 10)
                    self.entity_manager.add_pop_text("Hit!", t.x, t.y, (255,255,0))
                    score += 2  # Bonus points for shooting triangles
                    break  # Break inner loop since bullet is gone
                    
        return score, game_over

    def handle_explosion(self, stickman, score):
        """
        Handle explosion action: consume score and clear nearby stars/triangles, activate 3s shield.
        Returns: (updated_score, removed_count)
        """
        if score >= 1:  # EXPLOSION_COST is 1
            score -= 1  # EXPLOSION_COST
            cx, cy = stickman.x, stickman.y
            removed = self.entity_manager.clear_entities_in_radius(cx, cy, EXPLOSION_RADIUS)
            
            # add a colorful explosion effect (particles + rings)
            self.entity_manager.add_explosion(cx, cy)
            
            # activate 3-second shield
            stickman.activate_shield(3.0)
            
            # visual feedback: pop-up text and some firework particles
            self.entity_manager.add_pop_text(f"BOOM x{removed}", cx, cy - 20, (255,180,60))
            self.entity_manager.add_fireworks(cx, cy - 20, max(16, removed * 8))
            
            return score, removed
        else:
            # not enough score message
            self.entity_manager.add_pop_text("No score!", stickman.x, stickman.y - 30, (200,60,60))
            return score, 0