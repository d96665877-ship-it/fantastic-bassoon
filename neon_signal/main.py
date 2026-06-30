import pygame
import random
import math

pygame.init()

# -------------------------
# SCREEN & DISPLAY
# -------------------------
WIDTH, HEIGHT = 1200, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("NEON SIGNAL - PROTOGEN ADVENTURE")

clock = pygame.time.Clock()
FPS = 60

# -------------------------
# COLORS
# -------------------------
NEON_BLUE = (0, 150, 255)
NEON_PINK = (255, 50, 150)
NEON_CYAN = (0, 255, 200)
DARK_BG = (10, 10, 40)
PARK_BG = (20, 60, 20)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# -------------------------
# LOAD ASSETS
# -------------------------
try:
    player_img = pygame.image.load("assets/protogen.png")
    player_img = pygame.transform.scale(player_img, (80, 80))
except:
    # Fallback: create a simple circle if image not found
    player_img = pygame.Surface((80, 80), pygame.SRCALPHA)
    pygame.draw.circle(player_img, NEON_BLUE, (40, 40), 40)

try:
    city_music = "assets/neon_city_music.mp3"
    park_music = "assets/dog_park_music.mp3"
    pygame.mixer.music.load(city_music)
except:
    city_music = None
    park_music = None

try:
    jump_sfx = pygame.mixer.Sound("assets/jump.wav")
    glitch_sfx = pygame.mixer.Sound("assets/glitch_hit.wav")
except:
    jump_sfx = None
    glitch_sfx = None

# -------------------------
# PLAYER STATE
# -------------------------
player_x = WIDTH // 2
player_y = HEIGHT // 2
speed = 4
velocity_x = 0
velocity_y = 0

zone = "city"  # "city" or "park"
energy = 100
glitch_shards = 0
reputation = 0
hero_level = "Newcomer"

# NPC memory
dog_park_visited = False
city_saved = False
npc_met = {}
shops_visited = 0

# Gameplay state
dialogue_box = None
dialogue_timer = 0
glitch_enemies = []
collectibles = []
game_paused = False
show_stats = True

# -------------------------
# ENEMIES & COLLECTIBLES
# -------------------------
class GlitchEnemy:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 15
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-2, 2)
        self.health = 3
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        
        # Bounce off walls
        if self.x - self.radius < 0 or self.x + self.radius > WIDTH:
            self.vx *= -1
        if self.y - self.radius < 0 or self.y + self.radius > HEIGHT:
            self.vy *= -1
            
        self.x = max(self.radius, min(WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(HEIGHT - self.radius, self.y))
    
    def draw(self, surface):
        pygame.draw.circle(surface, NEON_PINK, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.radius, 2)

class Collectible:
    def __init__(self, x, y, shard_type="energy"):
        self.x = x
        self.y = y
        self.type = shard_type  # "energy", "shard", "reputation"
        self.radius = 10
        self.bob = 0
        self.bob_speed = 0.1
        
    def update(self):
        self.bob += self.bob_speed
        
    def draw(self, surface):
        bob_offset = math.sin(self.bob) * 5
        y_pos = int(self.y + bob_offset)
        
        if self.type == "shard":
            color = NEON_PINK
        elif self.type == "reputation":
            color = NEON_CYAN
        else:
            color = NEON_BLUE
            
        pygame.draw.circle(surface, color, (int(self.x), y_pos), self.radius)
        pygame.draw.circle(surface, WHITE, (int(self.x), y_pos), self.radius, 1)

# -------------------------
# MUSIC HANDLER
# -------------------------
def play_music(track):
    if track is None:
        return
    try:
        pygame.mixer.music.stop()
        pygame.mixer.music.load(track)
        pygame.mixer.music.play(-1)
    except:
        pass

# -------------------------
# REPUTATION SYSTEM
# -------------------------
def update_hero_level():
    global hero_level
    if reputation < 20:
        hero_level = "Newcomer"
    elif reputation < 50:
        hero_level = "Rising Star"
    elif reputation < 100:
        hero_level = "City Guardian"
    else:
        hero_level = "LEGENDARY PROTOGEN"

# -------------------------
# NPC DIALOGUE
# -------------------------
npc_lines = {
    "park_kid": [
        '"Are you... a Protogen?!"',
        '"Your tail is so fluffy!"',
        '"Can I take a picture with you?"',
    ],
    "park_owner": [
        '"The dogs love you!"',
        '"Come visit us anytime!"',
        '"You\'re a hero!"',
    ],
    "city_npc": [
        '"Thanks for keeping the city safe!"',
        '"Those glitch signals are scary..."',
        '"You\'re our protector!"',
    ],
    "generic": [
        '"Hey Dogday!"',
        '"Looking good today!"',
        '"Stay safe out there!"',
        '"The city needs you!"',
        '"You\'re awesome!"',
    ]
}

def show_dialogue(character, lines):
    global dialogue_box, dialogue_timer
    dialogue_box = (character, random.choice(lines))
    dialogue_timer = 180  # 3 seconds at 60 FPS

# -------------------------
# DRAW FUNCTIONS
# -------------------------
def draw_world():
    if zone == "city":
        screen.fill(DARK_BG)
        # Draw neon grid
        for x in range(0, WIDTH, 100):
            pygame.draw.line(screen, (30, 30, 80), (x, 0), (x, HEIGHT), 1)
        for y in range(0, HEIGHT, 100):
            pygame.draw.line(screen, (30, 30, 80), (0, y), (WIDTH, y), 1)
            
        # Zone indicator
        pygame.draw.rect(screen, NEON_BLUE, (WIDTH - 200, 10, 190, 50), 2)
        font = pygame.font.SysFont("arial", 20)
        zone_text = font.render("NEON CITY", True, NEON_BLUE)
        screen.blit(zone_text, (WIDTH - 190, 20))
    else:
        screen.fill(PARK_BG)
        # Draw trees
        for x in range(100, WIDTH, 300):
            pygame.draw.circle(screen, (50, 150, 50), (x, 150), 50)
            pygame.draw.rect(screen, (101, 67, 33), (x - 10, 200, 20, 100))
            
        # Zone indicator
        pygame.draw.rect(screen, NEON_CYAN, (WIDTH - 200, 10, 190, 50), 2)
        font = pygame.font.SysFont("arial", 20)
        zone_text = font.render("DOG PARK", True, NEON_CYAN)
        screen.blit(zone_text, (WIDTH - 190, 20))

def draw_hud():
    font_small = pygame.font.SysFont("arial", 18)
    font_big = pygame.font.SysFont("arial", 24, bold=True)
    
    y_offset = 80
    
    # Energy bar
    pygame.draw.rect(screen, (50, 50, 50), (20, y_offset, 200, 30), 2)
    energy_width = int((energy / 100) * 196)
    energy_color = NEON_BLUE if energy > 30 else NEON_PINK
    pygame.draw.rect(screen, energy_color, (22, y_offset + 2, energy_width, 26))
    energy_text = font_small.render(f"Energy: {int(energy)}%", True, WHITE)
    screen.blit(energy_text, (30, y_offset + 5))
    
    # Shards & Reputation
    y_offset += 50
    shards_text = font_small.render(f"Glitch Shards: {glitch_shards}", True, NEON_PINK)
    screen.blit(shards_text, (20, y_offset))
    
    y_offset += 30
    rep_text = font_small.render(f"Reputation: {reputation}", True, NEON_CYAN)
    screen.blit(rep_text, (20, y_offset))
    
    y_offset += 30
    level_text = font_big.render(f"Level: {hero_level}", True, NEON_CYAN)
    screen.blit(level_text, (20, y_offset))
    
    # Dialogue box
    if dialogue_box:
        char_name, line = dialogue_box
        box_width = 400
        box_height = 100
        box_x = WIDTH // 2 - box_width // 2
        box_y = HEIGHT - 150
        
        pygame.draw.rect(screen, (30, 30, 60), (box_x, box_y, box_width, box_height))
        pygame.draw.rect(screen, NEON_BLUE, (box_x, box_y, box_width, box_height), 3)
        
        name_font = pygame.font.SysFont("arial", 16, bold=True)
        line_font = pygame.font.SysFont("arial", 14)
        
        name_surface = name_font.render(char_name, True, NEON_CYAN)
        line_surface = line_font.render(line, True, WHITE)
        
        screen.blit(name_surface, (box_x + 15, box_y + 10))
        screen.blit(line_surface, (box_x + 15, box_y + 35))

# -------------------------
# GAME MECHANICS
# -------------------------
def spawn_glitch_enemy():
    if zone == "city" and random.random() < 0.01 and len(glitch_enemies) < 5:
        x = random.choice([0, WIDTH])
        y = random.randint(100, HEIGHT - 100)
        glitch_enemies.append(GlitchEnemy(x, y))

def spawn_collectible():
    if random.random() < 0.02 and len(collectibles) < 10:
        x = random.randint(100, WIDTH - 100)
        y = random.randint(100, HEIGHT - 100)
        
        # More likely to spawn energy in park, shards in city
        if zone == "park":
            ctype = random.choice(["energy", "energy", "reputation"])
        else:
            ctype = random.choice(["shard", "shard", "energy"])
            
        collectibles.append(Collectible(x, y, ctype))

def check_collectible_collision():
    global energy, glitch_shards, reputation
    
    for collectible in collectibles[:]:
        dist = math.sqrt((player_x - collectible.x)**2 + (player_y - collectible.y)**2)
        if dist < 50:
            if collectible.type == "energy":
                energy = min(100, energy + 10)
            elif collectible.type == "shard":
                glitch_shards += 1
            elif collectible.type == "reputation":
                reputation += 2
                update_hero_level()
            collectibles.remove(collectible)

def check_enemy_collision():
    global energy, dialogue_box, dialogue_timer
    
    for enemy in glitch_enemies[:]:
        dist = math.sqrt((player_x - enemy.x)**2 + (player_y - enemy.y)**2)
        if dist < 60:
            energy -= 2
            enemy.health -= 1
            if enemy.health <= 0:
                glitch_enemies.remove(enemy)
                glitch_shards += 1
                reputation += 5
                update_hero_level()
                dialogue_box = ("System", "Glitch destroyed!")
                dialogue_timer = 60

def check_zone_interaction():
    global zone, dog_park_visited, reputation, city_saved, dialogue_box, dialogue_timer
    
    # Transition to park
    if player_x > WIDTH - 100 and zone != "park":
        zone = "park"
        play_music(park_music)
        dialogue_box = ("Kid", '"Dogday is here!"')
        dialogue_timer = 120
        if not dog_park_visited:
            dog_park_visited = True
            reputation += 10
            update_hero_level()
    
    # Transition back to city
    elif player_x < 100 and zone != "city":
        zone = "city"
        play_music(city_music)
        dialogue_box = ("Neon City", "Welcome back, guardian...")
        dialogue_timer = 120

def update_energy():
    global energy
    
    if zone == "park":
        # Rest in park
        energy = min(100, energy + 0.1)
    else:
        # Drain in city
        energy -= 0.05
        if energy < 0:
            energy = 0

# -------------------------
# MAIN GAME LOOP
# -------------------------
play_music(city_music)

running = True
show_help = True
help_timer = 300

while running:
    clock.tick(FPS)
    
    # --------- INPUT ---------
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                game_paused = not game_paused
            if event.key == pygame.K_h:
                show_help = not show_help
    
    if game_paused:
        draw_world()
        font = pygame.font.SysFont("arial", 48, bold=True)
        pause_text = font.render("PAUSED", True, NEON_PINK)
        screen.blit(pause_text, (WIDTH // 2 - 150, HEIGHT // 2 - 50))
        font_small = pygame.font.SysFont("arial", 20)
        help_text = font_small.render("Press ESC to resume", True, WHITE)
        screen.blit(help_text, (WIDTH // 2 - 100, HEIGHT // 2 + 20))
        pygame.display.flip()
        continue
    
    # --------- MOVEMENT ---------
    keys = pygame.key.get_pressed()
    
    acceleration = 0.3
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        velocity_x = max(velocity_x - acceleration, -speed)
    elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        velocity_x = min(velocity_x + acceleration, speed)
    else:
        velocity_x *= 0.8
    
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        velocity_y = max(velocity_y - acceleration, -speed)
    elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
        velocity_y = min(velocity_y + acceleration, speed)
    else:
        velocity_y *= 0.8
    
    player_x += velocity_x
    player_y += velocity_y
    
    # Boundary check
    player_x = max(40, min(WIDTH - 40, player_x))
    player_y = max(40, min(HEIGHT - 40, player_y))
    
    # --------- GAMEPLAY LOGIC ---------
    spawn_glitch_enemy()
    spawn_collectible()
    check_collectible_collision()
    check_enemy_collision()
    check_zone_interaction()
    update_energy()
    
    # Update enemies and collectibles
    for enemy in glitch_enemies:
        enemy.update()
    for collectible in collectibles:
        collectible.update()
    
    # Update dialogue timer
    if dialogue_timer > 0:
        dialogue_timer -= 1
    else:
        dialogue_box = None
    
    # Update help timer
    if show_help:
        help_timer -= 1
        if help_timer < 0:
            show_help = False
    
    # --------- DRAWING ---------
    draw_world()
    
    # Draw enemies
    for enemy in glitch_enemies:
        enemy.draw(screen)
    
    # Draw collectibles
    for collectible in collectibles:
        collectible.draw(screen)
    
    # Draw player
    screen.blit(player_img, (player_x - 40, player_y - 40))
    
    # Draw HUD
    draw_hud()
    
    # Draw help text
    if show_help:
        font = pygame.font.SysFont("arial", 14)
        help_lines = [
            "Arrow Keys/WASD - Move",
            "ESC - Pause",
            "H - Toggle Help",
            "Right Edge - Dog Park | Left Edge - Return to City"
        ]
        for i, line in enumerate(help_lines):
            text = font.render(line, True, (150, 150, 150))
            screen.blit(text, (WIDTH - 300, 100 + i * 25))
    
    # Game Over check
    if energy <= 0:
        font = pygame.font.SysFont("arial", 48, bold=True)
        game_over_text = font.render("SYSTEM FAILURE", True, NEON_PINK)
        screen.blit(game_over_text, (WIDTH // 2 - 250, HEIGHT // 2 - 50))
        
        font_small = pygame.font.SysFont("arial", 24)
        restart_text = font_small.render("Restarting...", True, WHITE)
        screen.blit(restart_text, (WIDTH // 2 - 80, HEIGHT // 2 + 50))
        pygame.display.flip()
        pygame.time.wait(2000)
        
        # Reset
        player_x = WIDTH // 2
        player_y = HEIGHT // 2
        energy = 100
        glitch_enemies.clear()
        collectibles.clear()
    
    pygame.display.flip()

pygame.quit()
