import pygame
import random

# Initialize Pygame
pygame.init()

# Set up the display
WIDTH = 800
HEIGHT = 600
CELL_SIZE = 40
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pac-Man Level 1")

# Colors
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 0, 255)

# Game objects
class PacMan:
    def __init__(self):
        self.x = CELL_SIZE * 1  # Start near bottom left
        self.y = CELL_SIZE * 13
        self.speed = CELL_SIZE // 2  # 50% slower (was CELL_SIZE)
        self.direction = "right"
        self.has_moved = False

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

        # Wrap-around for top and bottom
        if new_y < 0:  # Exiting top
            new_y = HEIGHT - CELL_SIZE
        elif new_y >= HEIGHT:  # Exiting bottom
            new_y = 0

        if not any(wall.collidepoint(new_x, new_y) for wall in walls):
            self.x = new_x
            self.y = new_y
            self.has_moved = True

    def draw(self):
        pygame.draw.circle(screen, YELLOW, (self.x + CELL_SIZE//2, self.y + CELL_SIZE//2), CELL_SIZE//2)

class Ghost:
    def __init__(self):
        self.x = CELL_SIZE * 9  # Start in center
        self.y = CELL_SIZE * 6
        self.speed = CELL_SIZE // 2  # 50% slower (was CELL_SIZE)

    def move(self, pacman, walls):
        if not pacman.has_moved:  # Don't move until Pac-Man moves
            return

        # Get current grid position (adjusted for half-cell movement)
        current_x = self.x // CELL_SIZE
        current_y = self.y // CELL_SIZE
        target_x = pacman.x // CELL_SIZE
        target_y = pacman.y // CELL_SIZE

        # Possible moves (no diagonals)
        moves = [
            (0, -1),  # Up
            (0, 1),   # Down
            (-1, 0),  # Left
            (1, 0)    # Right
        ]

        # Calculate distances and filter valid moves
        valid_moves = []
        for dx, dy in moves:
            new_x = self.x + dx * self.speed
            new_y = self.y + dy * self.speed
            
            # Wrap-around for top and bottom
            if new_y < 0:  # Exiting top
                new_y = HEIGHT - CELL_SIZE
            elif new_y >= HEIGHT:  # Exiting bottom
                new_y = 0

            if not any(wall.collidepoint(new_x, new_y) for wall in walls):
                # Adjust distance calculation for wrap-around
                distance_x = abs(target_x - (self.x + dx * self.speed) // CELL_SIZE)
                distance_y = min(abs(target_y - (self.y + dy * self.speed) // CELL_SIZE),
                               abs(target_y - ((self.y + dy * self.speed) // CELL_SIZE + 15) % 15))
                distance = distance_x + distance_y
                valid_moves.append((dx, dy, distance))

        if valid_moves:
            # Choose move with shortest distance to Pac-Man
            best_move = min(valid_moves, key=lambda m: m[2])
            self.x += best_move[0] * self.speed
            self.y += best_move[1] * self.speed
            
            # Wrap-around for ghost
            if self.y < 0:
                self.y = HEIGHT - CELL_SIZE
            elif self.y >= HEIGHT:
                self.y = 0

    def draw(self):
        pygame.draw.rect(screen, RED, (self.x, self.y, CELL_SIZE, CELL_SIZE))

# Create maze with single-cell-width passages and no closed walls
def create_maze():
    walls = []
    # Grid is 20x15 (800x600 / 40)
    # Outer walls with gaps for wrap-around
    for x in range(0, WIDTH, CELL_SIZE):  # Top and bottom with gaps
        if x != CELL_SIZE * 9:  # Gap at center (x=360)
            walls.append(pygame.Rect(x, 0, CELL_SIZE, CELL_SIZE))
            walls.append(pygame.Rect(x, HEIGHT-CELL_SIZE, CELL_SIZE, CELL_SIZE))
    for y in range(CELL_SIZE, HEIGHT-CELL_SIZE, CELL_SIZE):  # Left and right
        walls.append(pygame.Rect(0, y, CELL_SIZE, CELL_SIZE))
        walls.append(pygame.Rect(WIDTH-CELL_SIZE, y, CELL_SIZE, CELL_SIZE))

    # Internal walls (all passages CELL_SIZE wide, no enclosed areas)
    walls.append(pygame.Rect(CELL_SIZE*2, CELL_SIZE*2, CELL_SIZE*6, CELL_SIZE))   # Top left
    walls.append(pygame.Rect(CELL_SIZE*11, CELL_SIZE*2, CELL_SIZE*6, CELL_SIZE))  # Top right
    walls.append(pygame.Rect(CELL_SIZE*2, CELL_SIZE*5, CELL_SIZE*4, CELL_SIZE))   # Middle left
    walls.append(pygame.Rect(CELL_SIZE*13, CELL_SIZE*5, CELL_SIZE*4, CELL_SIZE))  # Middle right
    walls.append(pygame.Rect(CELL_SIZE*2, CELL_SIZE*8, CELL_SIZE*6, CELL_SIZE))   # Middle lower left
    walls.append(pygame.Rect(CELL_SIZE*11, CELL_SIZE*8, CELL_SIZE*6, CELL_SIZE))  # Middle lower right
    walls.append(pygame.Rect(CELL_SIZE*2, CELL_SIZE*11, CELL_SIZE*4, CELL_SIZE))  # Bottom left
    walls.append(pygame.Rect(CELL_SIZE*13, CELL_SIZE*11, CELL_SIZE*4, CELL_SIZE)) # Bottom right
    walls.append(pygame.Rect(CELL_SIZE*2, CELL_SIZE*13, CELL_SIZE*6, CELL_SIZE))  # Bottom lower left
    walls.append(pygame.Rect(CELL_SIZE*11, CELL_SIZE*13, CELL_SIZE*6, CELL_SIZE)) # Bottom lower right

    walls.append(pygame.Rect(CELL_SIZE*3, CELL_SIZE*3, CELL_SIZE, CELL_SIZE*2))   # Left vertical 1
    walls.append(pygame.Rect(CELL_SIZE*16, CELL_SIZE*3, CELL_SIZE, CELL_SIZE*2))  # Right vertical 1
    walls.append(pygame.Rect(CELL_SIZE*8, CELL_SIZE*3, CELL_SIZE, CELL_SIZE*2))   # Middle left vertical
    walls.append(pygame.Rect(CELL_SIZE*11, CELL_SIZE*3, CELL_SIZE, CELL_SIZE*2))  # Middle right vertical
    walls.append(pygame.Rect(CELL_SIZE*3, CELL_SIZE*9, CELL_SIZE, CELL_SIZE*2))   # Left vertical 2
    walls.append(pygame.Rect(CELL_SIZE*16, CELL_SIZE*9, CELL_SIZE, CELL_SIZE*2))  # Right vertical 2
    walls.append(pygame.Rect(CELL_SIZE*8, CELL_SIZE*9, CELL_SIZE, CELL_SIZE*2))   # Middle left vertical 2
    walls.append(pygame.Rect(CELL_SIZE*11, CELL_SIZE*9, CELL_SIZE, CELL_SIZE*2))  # Middle right vertical 2

    return walls

# Create pellets
def create_pellets(walls):
    pellets = []
    for x in range(CELL_SIZE, WIDTH-CELL_SIZE, CELL_SIZE):
        for y in range(CELL_SIZE, HEIGHT-CELL_SIZE, CELL_SIZE):
            pellet = pygame.Rect(x + CELL_SIZE//4, y + CELL_SIZE//4, CELL_SIZE//2, CELL_SIZE//2)
            if not any(wall.colliderect(pellet) for wall in walls):
                pellets.append(pellet)
    return pellets

# Initialize game
walls = create_maze()
pellets = create_pellets(walls)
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
    ghost.move(pacman, walls)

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
    clock.tick(10)

pygame.quit()
