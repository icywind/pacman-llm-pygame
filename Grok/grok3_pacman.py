import pygame
import random

# Initialize Pygame
pygame.init()

# Set up the display
WIDTH = 800
HEIGHT = 600
CELL_SIZE = 40
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Simple Pac-Man")

# Colors
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 0, 255)

# Game objects
class PacMan:
    def __init__(self):
        self.x = CELL_SIZE
        self.y = CELL_SIZE
        self.speed = CELL_SIZE
        self.direction = "right"

    def move(self, walls):
        new_x, new_y = self.x, self.y
        
        if self.direction == "right":
            new_x += self.speed
        elif self.direction == "left":
            new_x -= self.speed
        elif self.direction == "up":
            new_y -= self.speed
        elif self.direction == "down":
            new_y += self.speed

        # Check collision with walls
        if not any(wall.collidepoint(new_x, new_y) for wall in walls):
            self.x = new_x
            self.y = new_y

    def draw(self):
        pygame.draw.circle(screen, YELLOW, (self.x + CELL_SIZE//2, self.y + CELL_SIZE//2), CELL_SIZE//2)

class Ghost:
    def __init__(self):
        self.x = WIDTH - CELL_SIZE * 2
        self.y = HEIGHT - CELL_SIZE * 2
        self.speed = CELL_SIZE // 2

    def move(self, pacman):
        if self.x < pacman.x:
            self.x += self.speed
        elif self.x > pacman.x:
            self.x -= self.speed
        if self.y < pacman.y:
            self.y += self.speed
        elif self.y > pacman.y:
            self.y -= self.speed

    def draw(self):
        pygame.draw.rect(screen, RED, (self.x, self.y, CELL_SIZE, CELL_SIZE))

# Create maze walls
walls = [
    pygame.Rect(0, 0, WIDTH, CELL_SIZE),  # Top
    pygame.Rect(0, HEIGHT-CELL_SIZE, WIDTH, CELL_SIZE),  # Bottom
    pygame.Rect(0, 0, CELL_SIZE, HEIGHT),  # Left
    pygame.Rect(WIDTH-CELL_SIZE, 0, CELL_SIZE, HEIGHT),  # Right
    pygame.Rect(CELL_SIZE*5, CELL_SIZE*5, CELL_SIZE*5, CELL_SIZE),  # Middle block
]

# Create pellets
pellets = []
for x in range(CELL_SIZE, WIDTH-CELL_SIZE, CELL_SIZE):
    for y in range(CELL_SIZE, HEIGHT-CELL_SIZE, CELL_SIZE):
        pellet = pygame.Rect(x + CELL_SIZE//4, y + CELL_SIZE//4, CELL_SIZE//2, CELL_SIZE//2)
        if not any(wall.colliderect(pellet) for wall in walls):
            pellets.append(pellet)

# Initialize game objects
pacman = PacMan()
ghost = Ghost()
score = 0
font = pygame.font.Font(None, 36)

# Game loop
clock = pygame.time.Clock()
running = True

while running:
    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RIGHT:
                pacman.direction = "right"
            elif event.key == pygame.K_LEFT:
                pacman.direction = "left"
            elif event.key == pygame.K_UP:
                pacman.direction = "up"
            elif event.key == pygame.K_DOWN:
                pacman.direction = "down"

    # Update game state
    pacman.move(walls)
    ghost.move(pacman)

    # Check for pellet collection
    for pellet in pellets[:]:
        if pygame.Rect(pacman.x, pacman.y, CELL_SIZE, CELL_SIZE).colliderect(pellet):
            pellets.remove(pellet)
            score += 10

    # Check for ghost collision
    if pygame.Rect(pacman.x, pacman.y, CELL_SIZE, CELL_SIZE).colliderect(
        pygame.Rect(ghost.x, ghost.y, CELL_SIZE, CELL_SIZE)):
        running = False

    # Draw everything
    screen.fill(BLACK)
    
    # Draw walls
    for wall in walls:
        pygame.draw.rect(screen, BLUE, wall)
    
    # Draw pellets
    for pellet in pellets:
        pygame.draw.rect(screen, WHITE, pellet)
    
    # Draw characters
    pacman.draw()
    ghost.draw()
    
    # Draw score
    score_text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (10, 10))

    pygame.display.flip()
    clock.tick(10)  # Control game speed

pygame.quit()
