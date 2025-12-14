import pygame
import logging
import math

logger = logging.getLogger("stickman")


class Stickman:
    def __init__(self, x, y, scale=1.0, color=(255, 255, 255)):
        self.x = x
        self.y = y
        self.scale = scale
        self.color = color

        # walking animation state
        self._phase = 0.0
        self._amplitude = 0.0
        self.swing_speed = 8.0
        self.max_angle = math.radians(30)

        # configurable attributes: movement speed (px/s) and level
        self.level = 0
        self.speed = 140  # base speed in px/s

        # health (hit points)
        self.max_health = 5
        self.health = self.max_health

        # shield timer (seconds)
        self._shield_time = 0.0

    def collision_radius(self):
        # return an approximate collision radius (scales with size)
        return int(16 * self.scale)

    def level_up(self, new_level):
        """Apply level-up effects: increase size and speed."""
        if new_level <= self.level:
            return
        self.level = new_level
        # each level: increase size and speed
        self.scale *= 1.1
        self.speed *= 1.2
        logger.info("stickman leveled up to %d: scale=%.2f speed=%.1f", self.level, self.scale, self.speed)

    def activate_shield(self, seconds):
        self._shield_time = max(self._shield_time, seconds)
        logger.info("shield activated for %.2fs", self._shield_time)

    def update_shield(self, dt):
        if self._shield_time > 0:
            self._shield_time -= dt
            # avoid floating-point residuals: clamp to zero
            if self._shield_time <= 1e-3:
                self._shield_time = 0.0

    def shield_time_left(self):
        return self._shield_time

    def is_shielded(self):
        return self._shield_time > 0.0

    def take_damage(self, amount=1):
        """Reduce health by amount and return True if dead."""
        if amount <= 0:
            return False
        self.health = max(0, self.health - int(amount))
        logger.info("stickman took %d damage, health now %d/%d", amount, self.health, self.max_health)
        return self.health == 0

    def heal(self, amount=1):
        """Heal up to max health."""
        if amount <= 0:
            return
        self.health = min(self.max_health, self.health + int(amount))

    def update(self, dt, vx, vy):
        moving = (abs(vx) > 0.001) or (abs(vy) > 0.001)
        target_amp = 1.0 if moving else 0.0
        lerp_speed = 10.0
        self._amplitude += (target_amp - self._amplitude) * min(1.0, dt * lerp_speed)
        if moving:
            # speed_factor makes the swing respond to movement magnitude
            speed_factor = 1.0 + min(2.0, math.hypot(vx, vy) / 6.0)
            self._phase += dt * self.swing_speed * speed_factor
        else:
            self._phase += dt * self.swing_speed * 0.2

    def draw(self, screen):
        logger.debug("draw called: x=%s y=%s scale=%s screen=%s amp=%.2f phase=%.2f",
                     self.x, self.y, self.scale, bool(screen), self._amplitude, self._phase)

        head_radius = int(12 * self.scale)
        body_h = int(40 * self.scale)
        arm_len = int(20 * self.scale)
        leg_len = int(24 * self.scale)

        cx, cy = int(self.x), int(self.y)

        # head
        head_center = (cx, cy - body_h//2 - head_radius)
        pygame.draw.circle(screen, self.color, head_center, head_radius, 2)

        # body line
        top = (cx, cy - body_h//2)
        bottom = (cx, cy + body_h//2)
        pygame.draw.line(screen, self.color, top, bottom, 2)

        # compute swing angle (arms/legs alternate)
        angle = math.sin(self._phase) * self.max_angle * self._amplitude
        arm_angle = angle
        leg_angle = -angle

        # arms
        arm_y = cy - body_h//4
        ax = cx - int(math.cos(arm_angle) * arm_len)
        ay = arm_y + int(math.sin(arm_angle) * arm_len)
        pygame.draw.line(screen, self.color, (cx, arm_y), (ax, ay), 2)
        ax2 = cx + int(math.cos(arm_angle) * arm_len)
        ay2 = arm_y - int(math.sin(arm_angle) * arm_len)
        pygame.draw.line(screen, self.color, (cx, arm_y), (ax2, ay2), 2)

        # legs
        leg_base = bottom
        lx = cx - int(math.cos(leg_angle) * leg_len)
        ly = leg_base[1] + int(math.sin(leg_angle) * leg_len)
        pygame.draw.line(screen, self.color, leg_base, (lx, ly), 2)
        rx = cx + int(math.cos(leg_angle) * leg_len)
        ry = leg_base[1] - int(math.sin(leg_angle) * leg_len)
        pygame.draw.line(screen, self.color, leg_base, (rx, ry), 2)

        # Draw shield visual (semi-transparent halo)
        if self.is_shielded():
            radius = int(self.collision_radius() * 1.8)
            surf = pygame.Surface((radius*2+4, radius*2+4), pygame.SRCALPHA)
            # gradient rings: layered semi-transparent circles (blueish)
            for i in range(6):
                a = int(120 * (1 - i/6))
                r = radius - i*3
                color = (80 + i*20, 150, 255, a)
                if r > 0:
                    pygame.draw.circle(surf, color, (radius+2, radius+2), r, 3)
            screen.blit(surf, (cx - radius - 2, cy - radius - 2))
