import random
import math
from src.config import WIDTH, HEIGHT

class Star:
    def __init__(self):
        margin = 20
        self.x = random.randint(margin, WIDTH - margin)
        self.y = random.randint(-20, -5)  # Spawn from top
        self.vx = random.uniform(-10, 10)  # Small horizontal movement
        self.vy = random.uniform(30, 80)   # Move downward
        self.radius = random.randint(3,6)
        self.lifespan = random.uniform(3.0, 7.0)
        self.age = 0.0
        self.color = (255, 255, random.randint(150,255))

    def update(self, dt):
        self.age += dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        # small random drift
        self.vx += random.uniform(-10, 10) * dt
        self.vy += random.uniform(-10, 10) * dt
        # bounce off window edges
        if self.x < 0 or self.x > WIDTH:
            self.vx *= -1
            self.x = max(0, min(WIDTH, self.x))
        if self.y < 0 or self.y > HEIGHT:
            self.vy *= -1
            self.y = max(0, min(HEIGHT, self.y))

    def draw(self, surf):
        # draw an improved rose flower shape
        x, y = int(self.x), int(self.y)
        # Draw petals (8 petals for a fuller rose look)
        petal_color = self.color
        center_color = (255, 255, 255)  # White center
        
        # Increase the overall size
        size_factor = self.radius * 1.5
        
        # Draw outer petals (larger)
        for i in range(8):
            angle = i * (2 * math.pi / 8)  # 8 petals evenly spaced
            petal_x = x + int(math.cos(angle) * size_factor * 0.5)
            petal_y = y + int(math.sin(angle) * size_factor * 0.5)
            pygame.draw.circle(surf, petal_color, (petal_x, petal_y), int(size_factor * 0.6))
        
        # Draw inner petals (smaller, slightly offset)
        for i in range(5):
            angle = i * (2 * math.pi / 5) + (math.pi / 8)  # Offset for layering effect
            petal_x = x + int(math.cos(angle) * size_factor * 0.2)
            petal_y = y + int(math.sin(angle) * size_factor * 0.2)
            pygame.draw.circle(surf, (min(255, petal_color[0] + 20), min(255, petal_color[1] + 20), min(255, petal_color[2] + 20)),
                              (petal_x, petal_y), int(size_factor * 0.4))
        
        # Draw center (larger)
        pygame.draw.circle(surf, center_color, (x, y), int(size_factor * 0.3))
        
        # Add a subtle highlight
        pygame.draw.circle(surf, (255, 255, 200), (x - int(size_factor * 0.1), y - int(size_factor * 0.1)), int(size_factor * 0.1))

    def alive(self):
        return self.age < self.lifespan


# Bullet class for shooting
class Bullet:
    def __init__(self, x, y, angle=0):
        self.x = x
        self.y = y
        speed = 200  # Bullet speed
        self.vx = math.sin(angle) * speed  # Horizontal velocity based on angle
        self.vy = -math.cos(angle) * speed  # Vertical velocity (negative for upward)
        self.radius = 3
        self.color = (255, 255, 0)  # Yellow color
        self.lifespan = 2.0  # Bullet disappears after 2 seconds
        self.age = 0.0

    def update(self, dt):
        self.age += dt
        self.x += self.vx * dt
        self.y += self.vy * dt

    def draw(self, surf):
        # Draw a simple bullet as a circle
        pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), self.radius)
        # Add a trail effect
        for i in range(3):
            alpha = 200 - i * 60
            radius = max(1, self.radius - i)
            color = (self.color[0], self.color[1], self.color[2], alpha)
            # Create a temporary surface for alpha blending
            temp_surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
            pygame.draw.circle(temp_surf, (*self.color, alpha), (radius, radius), radius)
            surf.blit(temp_surf, (int(self.x) - radius, int(self.y) - radius))

    def alive(self):
        return self.age < self.lifespan and self.y > 0  # Also remove if goes off screen

class PopText:
    def __init__(self, text, x, y, color=(255,255,0)):
        self.text = text
        self.x = x
        self.y = y
        self.color = color
        self.time_left = 0.9

    def update(self, dt):
        self.time_left -= dt
        self.y -= 20 * dt  # upward float effect

    def draw(self, surf, font):
        if self.time_left > 0:
            alpha = max(0, min(255, int(255 * (self.time_left / 0.9))))
            txt_surf = font.render(self.text, True, self.color)
            surf.blit(txt_surf, (int(self.x - txt_surf.get_width()/2), int(self.y - txt_surf.get_height()/2)))

# Triangle obstacle class
class TriangleObstacle:
    def __init__(self, difficulty=1.0):
        margin = 20
        self.x = random.uniform(margin, WIDTH - margin)
        self.y = random.uniform(-30, -10)  # Spawn from top
        self.size = random.uniform(14, 32) * difficulty
        self.vx = random.uniform(-20, 20)  # Small horizontal movement
        self.vy = random.uniform(40, 120) * difficulty  # Move downward, faster with difficulty
        self.lifespan = random.uniform(4.0, 9.0) / difficulty
        self.age = 0.0
        self.color = (200, 80, 60)

    def update(self, dt):
        self.age += dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        # bounce obstacle off window edges
        if self.x < 0 or self.x > WIDTH:
            self.vx *= -1
            self.x = max(0, min(WIDTH, self.x))
        if self.y < 0 or self.y > HEIGHT:
            self.vy *= -1
            self.y = max(0, min(HEIGHT, self.y))

    def alive(self):
        return self.age < self.lifespan

    def draw(self, surf):
        # draw an approximate equilateral triangle
        x = int(self.x); y = int(self.y); s = int(self.size)
        pts = [(x, y - s), (x - s, y + s), (x + s, y + s)]
        pygame.draw.polygon(surf, self.color, pts)
        # outline
        pygame.draw.polygon(surf, (255,255,255), pts, 1)

    def bounding_radius(self):
        return int(self.size * 1.1)

# Firework particle (simple implementation for level-up celebration)
class FireworkParticle:
    def __init__(self, x, y):
        angle = random.random() * math.tau
        speed = random.uniform(80, 300)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.x = x; self.y = y
        self.life = random.uniform(0.6, 1.6)
        self.age = 0.0
        self.color = (random.randint(150,255), random.randint(120,255), random.randint(60,255))

    def update(self, dt):
        self.age += dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        # simple damping
        self.vx *= 0.98
        self.vy *= 0.98

    def draw(self, surf):
        if self.age < self.life:
            alpha = max(0, int(255 * (1 - self.age / self.life)))
            pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), max(1, int(3 * (1 - self.age / self.life))))

# --- ExplosionEffect class and related lists ---
class ExplosionEffect:
    def __init__(self, x, y):
        self.x = x; self.y = y
        self.particles = []
        self.rings = []
        self.time = 0.0
        self.life = 1.6
        # 产生大量彩色粒子
        for _ in range(40):
            angle = random.random() * math.tau
            speed = random.uniform(80, 420)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            color = (random.randint(120,255), random.randint(80,255), random.randint(80,255))
            self.particles.append([x, y, vx, vy, color, random.uniform(0.7,1.3)])
        # rings: expanding colored rings (radius, speed, color, life)
        for i in range(3):
            col = (random.randint(120,255), random.randint(120,255), random.randint(80,255))
            self.rings.append([0 + i*6, 120 + i*60, col, 0.9 + i*0.3])

    def update(self, dt):
        self.time += dt
        for p in self.particles:
            # p: x,y,vx,vy,color,life
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[2] *= 0.96
            p[3] *= 0.96
            p[5] -= dt * 0.8
        for r in self.rings:
            r[0] += r[1] * dt  # radius increases
            r[3] -= dt
        # remove dead particles
        self.particles = [p for p in self.particles if p[5] > 0]
        self.rings = [r for r in self.rings if r[3] > 0]

    def draw(self, surf):
        # draw rings with additive-ish look using SRCALPHA surface
        for r in self.rings:
            rad, _, color, life = r
            if life <= 0: continue
            alpha = int(200 * max(0, life / 1.2))
            s = pygame.Surface((int(rad*2+6), int(rad*2+6)), pygame.SRCALPHA)
            pygame.draw.circle(s, (*color, alpha), (s.get_width()//2, s.get_height()//2), int(rad), 4)
            surf.blit(s, (int(self.x - rad - 3), int(self.y - rad - 3)), special_flags=0)
        # draw particles
        for p in self.particles:
            x, y, vx, vy, color, life = p
            if life > 0:
                r = max(1, int(3 * life))
                pygame.draw.circle(surf, color, (int(x), int(y)), r)

    def alive(self):
        return (len(self.particles) > 0) or (len(self.rings) > 0) or (self.time < self.life)


class EntityManager:
    def __init__(self):
        self.stars = []
        self.triangles = []
        self.pop_texts = []
        self.fireworks = []
        self.explosions = []
        self.bullets = []  # Add bullets list
        
        # Import pygame here to avoid circular imports
        global pygame, big_font
        import pygame
        pygame.font.init()
        big_font = pygame.font.SysFont(None, 40)

    def update(self, dt):
        # Update stars & triangles
        for s in self.stars[:]:
            s.update(dt)
            if not s.alive():
                self.stars.remove(s)

        for t in self.triangles[:]:
            t.update(dt)
            if not t.alive():
                self.triangles.remove(t)
                
        # Update pop texts, fireworks, explosion effects & bullets
        for p in self.pop_texts[:]:
            p.update(dt)
            if p.time_left <= 0:
                self.pop_texts.remove(p)

        for fw in self.fireworks[:]:
            fw.update(dt)
            if fw.age >= fw.life:
                self.fireworks.remove(fw)

        for ex in self.explosions[:]:
            ex.update(dt)
            if not ex.alive():
                self.explosions.remove(ex)
                
        # Update bullets
        for b in self.bullets[:]:
            b.update(dt)
            if not b.alive():
                self.bullets.remove(b)

    def spawn_star(self):
        self.stars.append(Star())

    def spawn_triangle(self, difficulty=1.0):
        self.triangles.append(TriangleObstacle(difficulty))

    def add_explosion(self, x, y):
        self.explosions.append(ExplosionEffect(x, y))

    def add_pop_text(self, text, x, y, color=(255,255,0)):
        self.pop_texts.append(PopText(text, x, y, color))

    def add_fireworks(self, x, y, count):
        for _ in range(count):
            self.fireworks.append(FireworkParticle(x, y))

    def shoot_bullet(self, x, y, count=1):
        if count == 1:
            # Single bullet straight up
            self.bullets.append(Bullet(x, y, 0))
        else:
            # Multiple bullets spread out at angles
            spread_angle = math.pi / 4  # 45 degrees total spread (22.5 degrees each side)
            start_angle = -spread_angle / 2
            angle_step = spread_angle / (count - 1) if count > 1 else 0

            for i in range(count):
                angle = start_angle + i * angle_step
                self.bullets.append(Bullet(x, y, angle))
        
    def get_bullets(self):
        return self.bullets[:]

    def reset(self):
        """Reset all entities for game restart"""
        self.stars.clear()
        self.triangles.clear()
        self.pop_texts.clear()
        self.fireworks.clear()
        self.explosions.clear()
        self.bullets.clear()

    def get_stars(self):
        return self.stars[:]

    def get_triangles(self):
        return self.triangles[:]

    def clear_entities_in_radius(self, center_x, center_y, radius):
        """Remove all stars and triangles within the given radius"""
        removed = 0
        # clear stars
        for s in self.stars[:]:
            if math.hypot(s.x - center_x, s.y - center_y) <= radius:
                self.stars.remove(s)
                removed += 1
        # clear triangle obstacles
        for t in self.triangles[:]:
            if math.hypot(t.x - center_x, t.y - center_y) <= radius:
                self.triangles.remove(t)
                removed += 1
        return removed

    def draw_entities(self, screen):
        # draw all objects
        for s in self.stars:
            s.draw(screen)

        for t in self.triangles:
            t.draw(screen)
            
        # draw bullets
        for b in self.bullets:
            b.draw(screen)

        # draw explosions (after obstacles/stars so they appear on top)
        for ex in self.explosions:
            ex.draw(screen)

        # draw pop texts & fireworks
        for p in self.pop_texts:
            p.draw(screen, big_font)

        for f in self.fireworks:
            f.draw(screen)