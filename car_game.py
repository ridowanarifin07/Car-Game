import pygame
import random
import math
import os
import json
from pygame.locals import *


pygame.init()

# --- Settings ---
WIDTH, HEIGHT = 900, 500
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Advanced Car Jump Game")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (130, 130, 130)
ROAD = (50, 50, 50)
YELLOW = (255, 255, 150)
BLUE = (30, 144, 255)
DARK_BLUE = (0, 51, 102)
RED = (220, 20, 60)
DARK_RED = (180, 0, 40)
GREEN = (34, 139, 34)
LIGHT_GREEN = (60, 179, 113)
BROWN = (139, 69, 19)
SKY_DAY = (135, 206, 250)
SKY_NIGHT = (15, 15, 35)
RAIN_COLOR = (180, 180, 255)
SUN_YELLOW = (255, 223, 0)
CLOUD_COLOR = (240, 240, 240)
SHIELD_COLOR = (0, 200, 255)
SPEED_COLOR = (255, 150, 0)
HEALTH_RED = (200, 30, 30)
HEALTH_BG = (100, 0, 0)

clock = pygame.time.Clock()
FPS = 60

# Fonts
FONT = pygame.font.SysFont('arial', 22)
BIG_FONT = pygame.font.SysFont('arial', 48)
NAME_FONT = pygame.font.SysFont('calibri', 24, italic=True)

# Sound placeholders - Replace with your own sound files if available
def load_sound(name):
    try:
        return pygame.mixer.Sound(name)
    except:
        return None

jump_sound = load_sound("jump.wav")
crash_sound = load_sound("crash.wav")
coin_sound = load_sound("coin.wav")
shield_sound = load_sound("shield.wav")
speed_sound = load_sound("speed.wav")
bg_music_path = "background.mp3"  # Replace or comment out if you don't have the file

# Start background music if available
if os.path.exists(bg_music_path):
    pygame.mixer.music.load(bg_music_path)
    pygame.mixer.music.set_volume(0.4)
    pygame.mixer.music.play(-1)

# Assets placeholders: Normally you’d load sprite images here
# For simplicity we use shapes/colors

# --- Game Variables ---
car_w, car_h = 100, 50
car_x = 100
car_y = HEIGHT - car_h - 70
car_vel_y = 0
jumping = False
gravity = 1.2
max_jump_speed = -20

obs_speed = 6
min_obs_speed = 6
max_obs_speed = 15

score = 0
high_scores = []
lives = 3
max_lives = 3
health = 100  # Health from 0 to 100
game_over = False
paused = False
tutorial = True

# Power-ups
powerup_active = False
powerup_type = None
powerup_timer = 0
powerup_duration = 300  # frames ~5 seconds at 60fps

# Level & theme
level = 1
theme = "day"  # day or night, changes every 10 points

# Particle effects
particles = []

# Weather
rain_active = False
rain_drops = []
max_rain_drops = 120
thunder_active = False
thunder_timer = 0

# Names for display
name1 = "Ridowan   "
name2 = "           Arifin  "

# Obstacle Types
OBSTACLE_TYPES = ['box', 'triangle', 'moving_box']

# Leaderboard file
LEADERBOARD_FILE = "leaderboard.json"

# Load leaderboard
def load_leaderboard():
    global high_scores
    if os.path.exists(LEADERBOARD_FILE):
        with open(LEADERBOARD_FILE, "r") as f:
            high_scores = json.load(f)
    else:
        high_scores = []

def save_leaderboard():
    global high_scores
    high_scores.sort(reverse=True)
    high_scores = high_scores[:5]  # keep top 5
    with open(LEADERBOARD_FILE, "w") as f:
        json.dump(high_scores, f)

# Car rectangle for collision
def car_rect():
    return pygame.Rect(car_x, int(car_y), car_w, car_h)

# Particle class for effects
class Particle:
    def __init__(self, x, y, dx, dy, size, color, life):
        self.x = x
        self.y = y
        self.dx = dx
        self.dy = dy
        self.size = size
        self.color = color
        self.life = life

    def update(self):
        self.x += self.dx
        self.y += self.dy
        self.life -= 1
        self.size = max(0, self.size - 0.1)

    def draw(self, surface):
        if self.life > 0 and self.size > 0:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.size))

# Obstacle class
class Obstacle:
    def __init__(self):
        self.type = random.choice(OBSTACLE_TYPES)
        self.speed = obs_speed + random.uniform(0, 1.5)
        self.x = WIDTH + random.randint(100, 400)
        self.y = HEIGHT - 80
        self.size = random.randint(40, 70)
        self.move_dir = 1
        self.move_range = 40
        self.start_y = self.y

    def update(self):
        self.x -= self.speed
        if self.type == 'moving_box':
            self.y += self.move_dir * 2
            if self.y > self.start_y + self.move_range or self.y < self.start_y - self.move_range:
                self.move_dir *= -1
        if self.x < -100:
            self.reset()

    def reset(self):
        self.type = random.choice(OBSTACLE_TYPES)
        self.speed = obs_speed + random.uniform(0, 1.5)
        self.x = WIDTH + random.randint(100, 400)
        self.y = HEIGHT - 80
        self.size = random.randint(40, 70)
        self.move_dir = 1
        self.move_range = 40
        self.start_y = self.y

    def draw(self, surface):
        if self.type == 'box':
            pygame.draw.rect(surface, RED, (self.x, self.y, self.size, self.size), border_radius=8)
        elif self.type == 'triangle':
            points = [(self.x, self.y + self.size), (self.x + self.size / 2, self.y), (self.x + self.size, self.y + self.size)]
            pygame.draw.polygon(surface, DARK_RED, points)
        elif self.type == 'moving_box':
            pygame.draw.rect(surface, (200, 0, 50), (self.x, self.y, self.size, self.size), border_radius=10)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.size, self.size)

# Power-up class
class PowerUp:
    def __init__(self):
        self.types = ['shield', 'speed', 'double_points']
        self.type = random.choice(self.types)
        self.x = WIDTH + random.randint(200, 700)
        self.y = HEIGHT - 120
        self.size = 30
        self.speed = obs_speed * 0.9

    def update(self):
        self.x -= self.speed
        if self.x < -50:
            self.reset()

    def reset(self):
        self.type = random.choice(self.types)
        self.x = WIDTH + random.randint(200, 700)
        self.y = HEIGHT - 120
        self.speed = obs_speed * 0.9

    def draw(self, surface):
        if self.type == 'shield':
            pygame.draw.circle(surface, SHIELD_COLOR, (int(self.x), int(self.y)), self.size // 2)
            pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.size // 2, 3)
            # shield icon (simple)
            pygame.draw.circle(surface, SHIELD_COLOR, (int(self.x), int(self.y),), 8)
        elif self.type == 'speed':
            pygame.draw.rect(surface, SPEED_COLOR, (self.x - self.size // 2, self.y - self.size // 2, self.size, self.size))
            # speed icon: simple lightning bolt
            points = [(self.x - 7, self.y - 10), (self.x + 3, self.y), (self.x - 5, self.y + 5), (self.x + 7, self.y + 10)]
            pygame.draw.lines(surface, WHITE, False, points, 3)
        elif self.type == 'double_points':
            pygame.draw.polygon(surface, (255, 215, 0), [(self.x, self.y - 15), (self.x - 10, self.y + 10), (self.x + 10, self.y + 10)])
            pygame.draw.polygon(surface, WHITE, [(self.x, self.y - 10), (self.x - 6, self.y + 6), (self.x + 6, self.y + 6)], 2)

    def get_rect(self):
        return pygame.Rect(self.x - self.size // 2, self.y - self.size // 2, self.size, self.size)

# Collectible class (coins)
class Collectible:
    def __init__(self):
        self.x = WIDTH + random.randint(150, 600)
        self.y = HEIGHT - 150
        self.size = 20
        self.speed = obs_speed * 0.9

    def update(self):
        self.x -= self.speed
        if self.x < -50:
            self.reset()

    def reset(self):
        self.x = WIDTH + random.randint(150, 600)
        self.y = HEIGHT - 150
        self.speed = obs_speed * 0.9

    def draw(self, surface):
        # simple gold coin circle with shine
        pygame.draw.circle(surface, (255, 223, 0), (int(self.x), int(self.y)), self.size // 2)
        pygame.draw.circle(surface, (255, 255, 150), (int(self.x - 5), int(self.y - 5)), self.size // 4)

    def get_rect(self):
        return pygame.Rect(self.x - self.size // 2, self.y - self.size // 2, self.size, self.size)

# Helper functions
def draw_health_bar(surface, x, y, health):
    width = 200
    height = 25
    pygame.draw.rect(surface, HEALTH_BG, (x, y, width, height))
    fill = (health / 100) * width
    pygame.draw.rect(surface, HEALTH_RED, (x, y, fill, height))
    pygame.draw.rect(surface, WHITE, (x, y, width, height), 2)

def draw_text_center(surface, text, font, color, x, y):
    rendered = font.render(text, True, color)
    surface.blit(rendered, (x - rendered.get_width() // 2, y))

def show_tutorial():
    win.fill(SKY_DAY)
    lines = [
        "Welcome to Advanced Car Jump Game!",
        "Controls:",
        "SPACE - Jump",
        "P - Pause/Resume",
        "Collect coins and power-ups!",
        "Avoid obstacles!",
        "Press any key to start..."
    ]
    y = HEIGHT // 2 - len(lines) * 20
    for line in lines:
        draw_text_center(win, line, FONT, BLACK, WIDTH // 2, y)
        y += 35
    pygame.display.update()

def draw_car(x, y):
    # More detailed car with body, windows, wheels, and exhaust smoke particles
    pygame.draw.rect(win, BLUE, (x, y, car_w, car_h), border_radius=12)
    pygame.draw.rect(win, DARK_BLUE, (x + 15, y + 10, 40, 25), border_radius=5)
    pygame.draw.circle(win, BLACK, (x + 30, y + car_h), 18)
    pygame.draw.circle(win, BLACK, (x + car_w - 30, y + car_h), 18)
    pygame.draw.circle(win, GRAY, (x + 30, y + car_h), 10)
    pygame.draw.circle(win, GRAY, (x + car_w - 30, y + car_h), 10)
    # Exhaust smoke particles
    if not jumping:
        particles.append(Particle(x + 10, y + car_h - 10, random.uniform(-0.5, -1.2), random.uniform(-1, -2), random.uniform(5, 7), GRAY, 20))

def draw_road():
    pygame.draw.rect(win, ROAD, (0, HEIGHT - 70, WIDTH, 70))
    # Road stripes
    stripe_width = 15
    stripe_height = 45
    gap = 40
    for i in range(30):
        x = (i * (stripe_width + gap)) - (pygame.time.get_ticks() // 5 % (stripe_width + gap))
        pygame.draw.rect(win, WHITE, (x, HEIGHT - 40, stripe_width, stripe_height), border_radius=5)

def draw_sun():
    sun_x, sun_y = WIDTH - 100, 100
    pygame.draw.circle(win, SUN_YELLOW, (sun_x, sun_y), 45)
    for i in range(12):
        angle = math.radians(i * 30)
        x1 = sun_x + math.cos(angle) * 55
        y1 = sun_y + math.sin(angle) * 55
        x2 = sun_x + math.cos(angle) * 75
        y2 = sun_y + math.sin(angle) * 75
        pygame.draw.line(win, SUN_YELLOW, (x1, y1), (x2, y2), 4)

def draw_cloud(x, y):
    pygame.draw.circle(win, CLOUD_COLOR, (x, y), 22)
    pygame.draw.circle(win, CLOUD_COLOR, (x + 28, y + 7), 22)
    pygame.draw.circle(win, CLOUD_COLOR, (x + 56, y), 22)
    pygame.draw.circle(win, CLOUD_COLOR, (x + 28, y - 15), 25)

def update_clouds(clouds):
    for cloud in clouds:
        cloud[0] += cloud[2]
        if cloud[0] > WIDTH + 60:
            cloud[0] = -60
            cloud[1] = random.randint(20, 100)
            cloud[2] = random.uniform(0.4, 1.2)

def draw_bird(x, y):
    pygame.draw.lines(win, BLACK, False, [(x, y), (x + 10, y - 7), (x + 20, y)], 3)

def draw_particles():
    for p in particles[:]:
        p.update()
        p.draw(win)
        if p.life <= 0 or p.size <= 0:
            particles.remove(p)

def draw_health_bar(surface, x, y, health):
    width = 250
    height = 25
    pygame.draw.rect(surface, HEALTH_BG, (x, y, width, height), border_radius=5)
    fill = (health / 100) * width
    pygame.draw.rect(surface, HEALTH_RED, (x, y, fill, height), border_radius=5)
    pygame.draw.rect(surface, WHITE, (x, y, width, height), 3, border_radius=5)

def draw_score_and_level():
    score_text = FONT.render(f"Score: {score}", True, BLACK)
    level_text = FONT.render(f"Level: {level}", True, BLACK)
    win.blit(score_text, (20, 20))
    win.blit(level_text, (20, 60))

def draw_names_top():
    name1_render = NAME_FONT.render(name1, True, (50, 50, 50))
    name2_render = NAME_FONT.render(name2, True, (50, 50, 50))
    win.blit(name1_render, (WIDTH // 2 - name1_render.get_width() // 2, 10))
    win.blit(name2_render, (WIDTH // 2 - name2_render.get_width() // 2, 35))

def draw_game_over():
    over_text = BIG_FONT.render("GAME OVER!", True, RED)
    info_text = FONT.render("Press 'R' to Restart", True, BLACK)
    win.blit(over_text, (WIDTH // 2 - over_text.get_width() // 2, HEIGHT // 2 - 80))
    win.blit(info_text, (WIDTH // 2 - info_text.get_width() // 2, HEIGHT // 2 - 20))
    name1_render = NAME_FONT.render(name1, True, (50, 50, 50))
    name2_render = NAME_FONT.render(name2, True, (50, 50, 50))
    win.blit(name1_render, (WIDTH // 2 - name1_render.get_width() // 2, HEIGHT // 2 + 40))
    win.blit(name2_render, (WIDTH // 2 - name2_render.get_width() // 2, HEIGHT // 2 + 70))

def draw_level_theme():
    # Simple color theme swap every 10 points
    if level % 2 == 1:
        win.fill(SKY_DAY)
        draw_sun()
        # Draw clouds
        for cloud in clouds:
            draw_cloud(cloud[0], cloud[1])
    else:
        win.fill(SKY_NIGHT)
        # Draw moon
        moon_x, moon_y = WIDTH - 100, 100
        pygame.draw.circle(win, (220, 220, 220), (moon_x, moon_y), 40)
        pygame.draw.circle(win, SKY_NIGHT, (moon_x - 15, moon_y - 10), 40)
        # Stars
        for star in stars:
            pygame.draw.circle(win, WHITE, star, 2)

def draw_trees():
    tree_base_x = 0
    while tree_base_x < WIDTH:
        # tree trunk
        pygame.draw.rect(win, BROWN, (tree_base_x + 10, HEIGHT - 140, 20, 60))
        # tree top
        pygame.draw.circle(win, GREEN, (tree_base_x + 20, HEIGHT - 160), 30)
        tree_base_x += 150

def draw_houses():
    base_x = 70
    house_colors = [
        (178, 34, 34),    # Firebrick red
        (30, 144, 255),   # Dodger blue
        (218, 165, 32),   # Goldenrod
        (34, 139, 34),    # Forest green
        (139, 69, 19)     # Saddle brown
    ]
    roof_color = (105, 105, 105)  # Dark gray for roofs
    
    for i in range(5):
        house_x = base_x + i * 180
        color = house_colors[i % len(house_colors)]
        
        # Base (first floor)
        pygame.draw.rect(win, color, (house_x, HEIGHT - 170, 90, 60), border_radius=8)
        # Second floor
        pygame.draw.rect(win, color, (house_x + 10, HEIGHT - 230, 70, 60), border_radius=8)
        # Roof (triangular)
        pygame.draw.polygon(win, roof_color, [
            (house_x, HEIGHT - 230), 
            (house_x + 45, HEIGHT - 270), 
            (house_x + 90, HEIGHT - 230)
        ])
        # Windows - simple rectangles
        pygame.draw.rect(win, (255, 255, 224), (house_x + 20, HEIGHT - 200, 20, 20), border_radius=4)
        pygame.draw.rect(win, (255, 255, 224), (house_x + 50, HEIGHT - 200, 20, 20), border_radius=4)
        pygame.draw.rect(win, (255, 255, 224), (house_x + 30, HEIGHT - 140, 30, 30), border_radius=5)

def draw_trees():
    tree_x = 20
    while tree_x < WIDTH:
        # Mango Tree - bigger round dark green top + yellow mangoes
        pygame.draw.rect(win, (101, 67, 33), (tree_x + 10, HEIGHT - 140, 20, 60), border_radius=5)  # trunk
        pygame.draw.circle(win, (0, 100, 0), (tree_x + 20, HEIGHT - 160), 35)  # canopy
        
        # Yellow mango fruits as small circles
        for offset in [-15, 0, 15]:
            pygame.draw.circle(win, (255, 215, 0), (tree_x + 20 + offset, HEIGHT - 170 + offset//2), 6)
        
        tree_x += 120
        
        # Apple Tree - lighter green round top + red apples
        pygame.draw.rect(win, (101, 67, 33), (tree_x + 10, HEIGHT - 140, 20, 60), border_radius=5)  # trunk
        pygame.draw.circle(win, (50, 205, 50), (tree_x + 20, HEIGHT - 160), 30)  # canopy
        
        # Red apples as small circles
        for offset in [-10, 5, 15]:
            pygame.draw.circle(win, (220, 20, 60), (tree_x + 20 + offset, HEIGHT - 165 + offset//3), 5)
        
        tree_x += 120

# Initialize clouds and stars
clouds = [[random.randint(0, WIDTH), random.randint(20, 100), random.uniform(0.4, 1.2)] for _ in range(6)]
stars = [[random.randint(0, WIDTH), random.randint(10, 120)] for _ in range(40)]

# Create obstacles, powerups, collectibles
obstacles = [Obstacle()]
powerups = [PowerUp()]
collectibles = [Collectible()]

# Rain initialization
rain_drops = [[random.randint(0, WIDTH), random.randint(-100, 0), random.uniform(-0.2, 0.2), random.uniform(4, 10)] for _ in range(max_rain_drops)]

def reset_game():
    global score, lives, health, obs_speed, level, game_over, powerup_active, powerup_type, powerup_timer, powerups, obstacles, collectibles
    score = 0
    lives = max_lives
    health = 100
    obs_speed = min_obs_speed
    level = 1
    game_over = False
    powerup_active = False
    powerup_type = None
    powerup_timer = 0
    obstacles.clear()
    obstacles.append(Obstacle())
    powerups.clear()
    powerups.append(PowerUp())
    collectibles.clear()
    collectibles.append(Collectible())

def check_collision(rect1, rect2):
    return rect1.colliderect(rect2)

# Main game loop
running = True

while running:
    clock.tick(FPS)

    keys = pygame.key.get_pressed()

    # --- Events ---
    for event in pygame.event.get():
        if event.type == QUIT:
            running = False
        if event.type == KEYDOWN:
            if tutorial:
                tutorial = False
            if event.key == K_SPACE and not jumping and not paused and not game_over:
                car_vel_y = max_jump_speed
                jumping = True
                if jump_sound: jump_sound.play()
            if event.key == K_p:
                paused = not paused
            if event.key == K_r and game_over:
                reset_game()

    if paused or tutorial or game_over:
        # Draw tutorial or pause or game over screen
        if tutorial:
            show_tutorial()
        elif paused:
            draw_level_theme()
            draw_road()
            draw_car(car_x, car_y)
            for obs in obstacles:
                obs.draw(win)
            for pwr in powerups:
                pwr.draw(win)
            for c in collectibles:
                c.draw(win)
            draw_particles()
            draw_health_bar(win, WIDTH - 270, 20, health)
            draw_score_and_level()
            draw_names_top()
            draw_text_center(win, "PAUSED - Press P to Resume", FONT, RED, WIDTH//2, HEIGHT//2)
            pygame.display.update()
        else:
            draw_level_theme()
            draw_road()
            draw_car(car_x, car_y)
            for obs in obstacles:
                obs.draw(win)
            for pwr in powerups:
                pwr.draw(win)
            for c in collectibles:
                c.draw(win)
            draw_particles()
            draw_health_bar(win, WIDTH - 270, 20, health)
            draw_score_and_level()
            draw_game_over()
            pygame.display.update()
        continue

    # --- Game logic ---

    # Update car vertical movement (jumping)
    if jumping:
        car_vel_y += gravity
        car_y += car_vel_y
        if car_y >= HEIGHT - car_h - 70:
            car_y = HEIGHT - car_h - 70
            jumping = False
            car_vel_y = 0
            # Dust particles on landing
            for _ in range(12):
                particles.append(Particle(car_x + 50, car_y + car_h, random.uniform(-3, 3), random.uniform(-2, 0), random.uniform(3, 6), BROWN, 15))

    # Update obstacles
    for obs in obstacles:
        obs.update()

    # Possibly add new obstacles randomly
    if len(obstacles) < 3 and random.random() < 0.02:
        obstacles.append(Obstacle())

    # Update power-ups
    for pwr in powerups:
        pwr.update()

    # Possibly add new power-ups randomly
    if len(powerups) < 2 and random.random() < 0.005:
        powerups.append(PowerUp())

    # Update collectibles
    for c in collectibles:
        c.update()

    # Possibly add new collectibles randomly
    if len(collectibles) < 3 and random.random() < 0.01:
        collectibles.append(Collectible())

    # Check collisions with obstacles
    car_box = car_rect()
    hit_obstacle = False
    for obs in obstacles:
        if check_collision(car_box, obs.get_rect()):
            hit_obstacle = True
            break

    if hit_obstacle and not powerup_active or (powerup_active and powerup_type != 'shield'):
        health -= 20
        if crash_sound: crash_sound.play()
        if health <= 0:
            lives -= 1
            health = 100
            if lives <= 0:
                game_over = True

    # Check collisions with power-ups
    for pwr in powerups:
        if check_collision(car_box, pwr.get_rect()):
            powerup_active = True
            powerup_type = pwr.type
            powerup_timer = powerup_duration
            if pwr.type == 'shield' and shield_sound: shield_sound.play()
            if pwr.type == 'speed' and speed_sound: speed_sound.play()
            # Remove the power-up after collection
            powerups.remove(pwr)
            break

    # Check collisions with collectibles
    for c in collectibles:
        if check_collision(car_box, c.get_rect()):
            score += 1
            if coin_sound: coin_sound.play()
            collectibles.remove(c)
            break

    # Power-up effects
    if powerup_active:
        powerup_timer -= 1
        if powerup_type == 'speed':
            obs_speed = max_obs_speed
        elif powerup_type == 'double_points':
            # Just an example, double points means increase score faster
            score += 0.02  # fractional score increase for effect
        else:
            obs_speed = min_obs_speed
        if powerup_timer <= 0:
            powerup_active = False
            powerup_type = None
            obs_speed = min_obs_speed

    # Update level & theme
    level = score // 10 + 1

    # Dynamic theme
    if level % 2 == 0:
        theme = "night"
    else:
        theme = "day"

    # Weather effects based on score
    if score >= 5:
        rain_active = True
    else:
        rain_active = False

    if rain_active:
        # Thunder flashes sometimes
        thunder_timer -= 1
        if thunder_timer <= 0:
            thunder_timer = random.randint(200, 400)
            thunder_active = True
        if thunder_active:
            if random.random() < 0.1:
                thunder_active = False

    # Update clouds
    update_clouds(clouds)

    # --- Drawing ---
    # Background & theme
    draw_level_theme()
    draw_road()
    draw_trees()
    draw_houses()

    # Draw rain if active
    if rain_active:
        draw_rain()

    # Draw obstacles
    for obs in obstacles:
        obs.draw(win)

    # Draw powerups
    for pwr in powerups:
        pwr.draw(win)

    # Draw collectibles
    for c in collectibles:
        c.draw(win)

    # Draw car
    draw_car(car_x, car_y)

    # Draw particles
    draw_particles()

    # Draw health bar
    draw_health_bar(win, WIDTH - 270, 20, health)

    # Draw score and level
    draw_score_and_level()

    # Show names between points 2 and 6
    if 2 <= score < 6:
        draw_names_top()

    pygame.display.update()

pygame.quit()
