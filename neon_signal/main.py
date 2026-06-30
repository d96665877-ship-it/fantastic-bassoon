import pygame
import random
import math

pygame.init()

# Screen setup
WIDTH, HEIGHT = 900, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("NEON SIGNAL - Protogen Adventure")
clock = pygame.time.Clock()

# Colors
DARK_BLUE = (10, 10, 40)
NEON_BLUE = (0, 150, 255)
NEON_PINK = (255, 50, 150)
NEON_CYAN = (0, 255, 200)
WHITE = (255, 255, 255)
PARK_GREEN = (20, 60, 20)

# Player
player_x = WIDTH // 2
player_y = HEIGHT // 2
player_size = 40
player_speed = 3

# Game state
zone = "city"  # "city" or "park"
energy = 100
shards = 0
reputation = 0
level = "Newcomer"

# Game objects
enemies = []
pickups = []
dialogue_text = ""
dialogue_timer = 0

# Load assets with fallbacks
def load_image(path, size):
    try:
        img = pygame.image.load(path)
        return pygame.transform.scale(img, size)
    except:
        surface = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.circle(surface, NEON_BLUE, (size[0]//2, size[1]//2), size[0]//2)
        return surface

player_img = load_image("assets/protogen.png", (80, 80))

# Enemy class
class Enemy:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = 12
        self.vx = random.uniform(-1.5, 1.5)
        self.vy = random.uniform(-1.5, 1.5)
        self.health = 2
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        
        if self.x <= self.size or self.x >= WIDTH - self.size:
            self.vx *= -1
        if self.y <= self.size or self.y >= HEIGHT - self.size:
            self.vy *= -1
        
        self.x = max(self.size, min(WIDTH - self.size, self.x))
        self.y = max(self.size, min(HEIGHT - self.size, self.y))
    
    def draw(self):
        pygame.draw.circle(screen, NEON_PINK, (int(self.x), int(self.y)), self.size)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.size, 1)

# Pickup class
class Pickup:
    def __init__(self, x, y, ptype):
        self.x = x
        self.y = y
        self.type = ptype  # "energy", "shard", "rep"
        self.size = 8
        self.bob = 0
    
    def update(self):
        self.bob += 0.05
    
    def draw(self):
        bob_y = self.y + math.sin(self.bob) * 3
        
        if self.type == "shard":
            color = NEON_PINK
        elif self.type == "rep":
            color = NEON_CYAN
        else:
            color = NEON_BLUE
        
        pygame.draw.circle(screen, color, (int(self.x), int(bob_y)), self.size)

# Draw world
def draw_world():
    if zone == "city":
        screen.fill(DARK_BLUE)
        # Neon grid
        for i in range(0, WIDTH, 80):
            pygame.draw.line(screen, (30, 30, 80), (i, 0), (i, HEIGHT))
        for i in range(0, HEIGHT, 80):
            pygame.draw.line(screen, (30, 30, 80), (0, i), (WIDTH, i))
    else:
        screen.fill(PARK_GREEN)
        # Trees
        for x in range(100, WIDTH, 200):
            pygame.draw.circle(screen, (50, 150, 50), (x, 100), 40)
            pygame.draw.rect(screen, (101, 67, 33), (x - 8, 140, 16, 80))

def draw_hud():
    font = pygame.font.SysFont("arial", 18)
    small_font = pygame.font.SysFont("arial", 14)
    
    # Energy bar
    pygame.draw.rect(screen, (50, 50, 50), (10, 10, 150, 20), 2)
    bar_width = int(150 * (energy / 100))
    color = NEON_BLUE if energy > 30 else NEON_PINK
    pygame.draw.rect(screen, color, (11, 11, bar_width - 1, 18))
    
    # Stats
    stats = [
        f"Energy: {int(energy)}%",
        f"Shards: {shards}",
        f"Rep: {reputation}",
        f"Level: {level}",
        f"Zone: {zone.upper()}"
    ]
    
    for i, stat in enumerate(stats):
        text = font.render(stat, True, WHITE)
        screen.blit(text, (10, 40 + i * 25))
    
    # Dialogue
    if dialogue_timer > 0:
        text = small_font.render(dialogue_text, True, NEON_CYAN)
        screen.blit(text, (WIDTH // 2 - 150, HEIGHT - 40))

def update_level():
    global level
    if reputation < 20:
        level = "Newcomer"
    elif reputation < 50:
        level = "Rising Star"
    elif reputation < 100:
        level = "Guardian"
    else:
        level = "LEGEND"

def show_dialogue(text):
    global dialogue_text, dialogue_timer
    dialogue_text = text
    dialogue_timer = 120

def spawn_enemy():
    if zone == "city" and random.random() < 0.008 and len(enemies) < 4:
        x = random.choice([50, WIDTH - 50])
        y = random.randint(100, HEIGHT - 100)
        enemies.append(Enemy(x, y))

def spawn_pickup():
    if random.random() < 0.015 and len(pickups) < 8:
        x = random.randint(50, WIDTH - 50)
        y = random.randint(50, HEIGHT - 50)
        
        if zone == "park":
            ptype = random.choice(["energy", "energy", "rep"])
        else:
            ptype = random.choice(["shard", "shard", "energy"])
        
        pickups.append(Pickup(x, y, ptype))

# Main loop
running = True

while running:
    clock.tick(60)
    
    # Input
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    keys = pygame.key.get_pressed()
    
    # Movement
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        player_x -= player_speed
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        player_x += player_speed
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        player_y -= player_speed
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        player_y += player_speed
    
    # Boundaries
    player_x = max(player_size, min(WIDTH - player_size, player_x))
    player_y = max(player_size, min(HEIGHT - player_size, player_y))
    
    # Zone transition
    if player_x > WIDTH - 50 and zone == "city":
        zone = "park"
        show_dialogue("Welcome to the Dog Park!")
        reputation += 5
        update_level()
    elif player_x < 50 and zone == "park":
        zone = "city"
        show_dialogue("Back in the city...")
    
    # Energy system
    if zone == "park":
        energy = min(100, energy + 0.08)
    else:
        energy -= 0.03
    
    # Spawn objects
    spawn_enemy()
    spawn_pickup()
    
    # Update enemies
    for enemy in enemies[:]:
        enemy.update()
        
        # Collision with player
        dist = math.sqrt((player_x - enemy.x)**2 + (player_y - enemy.y)**2)
        if dist < player_size + enemy.size:
            energy -= 1
            enemy.health -= 1
            if enemy.health <= 0:
                enemies.remove(enemy)
                shards += 1
                reputation += 5
                update_level()
                show_dialogue("Glitch defeated!")
    
    # Update pickups
    for pickup in pickups[:]:
        pickup.update()
        
        dist = math.sqrt((player_x - pickup.x)**2 + (player_y - pickup.y)**2)
        if dist < player_size + pickup.size + 10:
            if pickup.type == "energy":
                energy = min(100, energy + 15)
            elif pickup.type == "shard":
                shards += 1
            elif pickup.type == "rep":
                reputation += 3
                update_level()
            pickups.remove(pickup)
    
    # Update dialogue
    if dialogue_timer > 0:
        dialogue_timer -= 1
    
    # Game Over
    if energy <= 0:
        font = pygame.font.SysFont("arial", 48, bold=True)
        screen.fill(DARK_BLUE)
        text = font.render("SYSTEM FAILURE", True, NEON_PINK)
        screen.blit(text, (WIDTH // 2 - 220, HEIGHT // 2 - 30))
        pygame.display.flip()
        pygame.time.wait(2000)
        
        # Reset
        player_x = WIDTH // 2
        player_y = HEIGHT // 2
        energy = 100
        enemies.clear()
        pickups.clear()
    
    # Draw
    draw_world()
    
    # Draw enemies
    for enemy in enemies:
        enemy.draw()
    
    # Draw pickups
    for pickup in pickups:
        pickup.draw()
    
    # Draw player
    screen.blit(player_img, (player_x - 40, player_y - 40))
    
    # Draw HUD
    draw_hud()
    
    # Draw controls
    font = pygame.font.SysFont("arial", 12)
    controls = font.render("ARROWS/WASD to move | Right = Park | Left = City", True, (100, 100, 100))
    screen.blit(controls, (10, HEIGHT - 25))
    
    pygame.display.flip()

pygame.quit()
