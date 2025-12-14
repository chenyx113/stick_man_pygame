import pygame
import sys
import logging
import random
import math
from src.stickman import Stickman
from src.controls import handle_movement

# logging configuration (INFO)
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')
logging.disable(logging.DEBUG)
logger = logging.getLogger("main")

pygame.init()
logger.info("pygame initialized: %s", pygame.get_init())

WIDTH, HEIGHT = 800, 600
BG = (30, 30, 30)
screen = pygame.display.set_mode((WIDTH, HEIGHT))
logger.info("display created: %s", screen)

# --- Explosion configuration ---
EXPLOSION_RADIUS = 120  # explosion radius in pixels
EXPLOSION_COST = 1      # score cost per explosion

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 28)
big_font = pygame.font.SysFont(None, 40)

stickman = Stickman(WIDTH // 2, HEIGHT // 2, scale=1.0, color=(240,240,240))

# Stars and pop-up text system
class Star:
    def __init__(self):
        margin = 20
        self.x = random.randint(margin, WIDTH - margin)
        self.y = random.randint(margin, HEIGHT - margin)
        angle = random.random() * math.tau
        speed = random.uniform(10, 60)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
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
        # draw a simple star (cross shape)
        x, y = int(self.x), int(self.y)
        pygame.draw.circle(surf, self.color, (x, y), self.radius)
        # small highlight lines
        pygame.draw.line(surf, (255,255,255), (x - self.radius, y), (x + self.radius, y), 1)
        pygame.draw.line(surf, (255,255,255), (x, y - self.radius), (x, y + self.radius), 1)

    def alive(self):
        return self.age < self.lifespan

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

    def draw(self, surf):
        if self.time_left > 0:
            alpha = max(0, min(255, int(255 * (self.time_left / 0.9))))
            txt_surf = big_font.render(self.text, True, self.color)
            surf.blit(txt_surf, (int(self.x - txt_surf.get_width()/2), int(self.y - txt_surf.get_height()/2)))

# Triangle obstacle class
class TriangleObstacle:
    def __init__(self, difficulty=1.0):
        margin = 20
        self.x = random.uniform(margin, WIDTH - margin)
        self.y = random.uniform(margin, HEIGHT - margin)
        self.size = random.uniform(14, 32) * difficulty
        angle = random.random() * math.tau
        base_speed = random.uniform(20, 90) * difficulty
        self.vx = math.cos(angle) * base_speed
        self.vy = math.sin(angle) * base_speed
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

explosions = []  # active explosion effects

# spawn / difficulty control
spawn_timer = 0.0
star_interval = 0.6
triangle_timer = 0.0
triangle_interval = 2.5  # 基础障碍生成间隔
difficulty = 1.0

# level thresholds (trigger level-up when reached)
level_thresholds = [20, 40, 60]
current_level_index = 0
level_firework_time = 1.8
level_firework_timer = 0.0
show_level = False

frame_count = 0
running = True

# control mode: 'keyboard' or 'mouse'
control_mode = 'keyboard'

# initialize entity lists and score (must be before main loop)
stars = []
triangles = []
pop_texts = []
fireworks = []
explosions = []
score = 0

while running:
    dt = clock.tick(60) / 1000.0
    frame_count += 1

    # update shield timer at the start of each frame so it takes effect before collisions
    stickman.update_shield(dt)
    
    for evt in pygame.event.get():
        if evt.type == pygame.QUIT:
            running = False
        elif evt.type == pygame.KEYDOWN:
            # Ctrl+M to enable mouse mode, Ctrl+K to enable keyboard mode
            if evt.key == pygame.K_m and (evt.mod & pygame.KMOD_CTRL):
                control_mode = 'mouse'
            elif evt.key == pygame.K_k and (evt.mod & pygame.KMOD_CTRL):
                control_mode = 'keyboard'
            elif evt.key == pygame.K_ESCAPE:
                running = False
            elif evt.key == pygame.K_a:
                # Explosion action: consume score and clear nearby stars/triangles, activate 3s shield
                if score >= EXPLOSION_COST:
                    score -= EXPLOSION_COST
                    cx, cy = stickman.x, stickman.y
                    removed = 0
                    # clear stars
                    for s in stars[:]:
                        if math.hypot(s.x - cx, s.y - cy) <= EXPLOSION_RADIUS:
                            stars.remove(s)
                            removed += 1
                    # clear triangle obstacles
                    for t in triangles[:]:
                        if math.hypot(t.x - cx, t.y - cy) <= EXPLOSION_RADIUS:
                            triangles.remove(t)
                            removed += 1
                    # add a colorful explosion effect (particles + rings)
                    explosions.append(ExplosionEffect(cx, cy))
                    # activate 3-second shield
                    stickman.activate_shield(3.0)
                    # visual feedback: pop-up text and some firework particles
                    pop_texts.append(PopText(f"BOOM x{removed}", cx, cy - 20, (255,180,60)))
                    for _ in range(max(16, removed * 8)):
                        fireworks.append(FireworkParticle(cx, cy - 20))
                else:
                    # not enough score message
                    pop_texts.append(PopText("No score!", stickman.x, stickman.y - 30, (200,60,60)))
        # ...existing event handling...

    screen.fill(BG)

    prev_x, prev_y = stickman.x, stickman.y
    # pass control_mode to movement handler
    handle_movement(stickman, dt, control_mode)
    dx = stickman.x - prev_x
    dy = stickman.y - prev_y
    stickman.update(dt, dx, dy)

    # boundary limits
    margin = stickman.collision_radius()
    stickman.x = max(margin, min(WIDTH - margin, stickman.x))
    stickman.y = max(margin, min(HEIGHT - margin, stickman.y))

    # draw current control mode hint
    mode_surf = font.render(f"Mode: {control_mode}", True, (200,200,200))
    screen.blit(mode_surf, (WIDTH - mode_surf.get_width() - 10, 10))

    # spawn stars (frequency scales with difficulty)
    spawn_timer += dt
    if spawn_timer >= star_interval:
        spawn_timer = 0.0
        star_interval = random.uniform(0.3 / difficulty, 1.2 / difficulty)
        stars.append(Star())

    # spawn triangles (obstacles)
    triangle_timer += dt
    if triangle_timer >= triangle_interval / difficulty:
        triangle_timer = 0.0
    # higher difficulty -> obstacles are larger/faster
        triangles.append(TriangleObstacle(difficulty))

    # update stars & triangles
    for s in stars[:]:
        s.update(dt)
        if not s.alive():
            stars.remove(s)

    for t in triangles[:]:
        t.update(dt)
        if not t.alive():
            triangles.remove(t)

    # collision detection: stars
    for s in stars[:]:
        dist = math.hypot(s.x - stickman.x, s.y - stickman.y)
        if dist < (s.radius + stickman.collision_radius()):
            stars.remove(s)
            score += 1
            text = random.choice(["good", "great", "nice", "yay"])
            color = (random.randint(180,255), random.randint(120,255), random.randint(60,255))
            pop_texts.append(PopText(text, s.x, s.y, color))

    # collision detection: triangle obstacles (using bounding circle approximation)
    for t in triangles[:]:
        dist = math.hypot(t.x - stickman.x, t.y - stickman.y)
        if dist < (t.bounding_radius() + stickman.collision_radius()):
            # apply penalty and remove obstacle
            triangles.remove(t)
            penalty = int(3 * difficulty)
            score = max(0, score - penalty)
            pop_texts.append(PopText(f"-{penalty}", stickman.x, stickman.y, (255,80,60)))

    # update pop texts, fireworks & explosion effects
    for p in pop_texts[:]:
        p.update(dt)
        if p.time_left <= 0:
            pop_texts.remove(p)

    for fw in fireworks[:]:
        fw.update(dt)
        if fw.age >= fw.life:
            fireworks.remove(fw)

    for ex in explosions[:]:
        ex.update(dt)
        if not ex.alive():
            explosions.remove(ex)

    # level-up check
    if current_level_index < len(level_thresholds) and score >= level_thresholds[current_level_index]:
        # level up
        current_level_index += 1
        new_level = current_level_index
        stickman.level_up(new_level)
        # increase overall difficulty: more/faster obstacles
        difficulty *= 1.35
        # trigger fireworks: spawn a batch of particles
        cx, cy = stickman.x, stickman.y - 30
        for _ in range(40):
            fireworks.append(FireworkParticle(cx, cy))
        # pop-up congratulatory message
        pop_texts.append(PopText(f"Level {new_level}!", stickman.x, stickman.y - 60, (255,215,0)))

    # draw all objects
    for s in stars:
        s.draw(screen)

    for t in triangles:
        t.draw(screen)

    stickman.draw(screen)

    for p in pop_texts:
        p.draw(screen)

    for f in fireworks:
        f.draw(screen)

    # UI: score & level
    score_surf = font.render(f"Score: {score}", True, (220,220,220))
    screen.blit(score_surf, (10, 10))
    level_display = font.render(f"Level: {stickman.level}", True, (220,220,220))
    screen.blit(level_display, (10, 36))

    # draw explosions (after obstacles/stars so they appear on top)
    for ex in explosions:
        ex.draw(screen)

    # draw stickman and UI
    stickman.draw(screen)

    # draw pop texts & fireworks
    for p in pop_texts:
        p.draw(screen)

    for f in fireworks:
        f.draw(screen)

    # draw shield timer UI
    shield_left = stickman.shield_time_left()
    if shield_left > 0:
        sh_surf = font.render(f"Shield: {shield_left:.1f}s", True, (140,220,255))
        screen.blit(sh_surf, (WIDTH - sh_surf.get_width() - 10, 36))

    pygame.display.flip()

logger.info("main loop exited")
pygame.quit()
sys.exit()