import pygame
import random
from layout_manager import LayoutManager
from layouts import ORIGINAL_LAYOUT, LAYOUT2, LAYOUT3

# Initialize Pygame
pygame.init()

# Constants
CELL_SIZE = 40
COLS = 15
ROWS = 15
WIDTH = COLS * CELL_SIZE
HEIGHT = ROWS * CELL_SIZE
FPS = 5
GHOST_ACTIVATION_SCORE = 100

# Colors
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)

# Current layout selection - change this to switch layouts
# Options: ORIGINAL_LAYOUT, LAYOUT2, LAYOUT3
current_layout = ORIGINAL_LAYOUT

class Pacman:
    def __init__(self, layout_manager):
        self.row = 1
        self.col = 1
        self.direction = [0, 0]
        self.score = 0
        self.layout_manager = layout_manager

    def move(self):
        new_row = self.row + self.direction[0]
        new_col = self.col + self.direction[1]

        if (0 <= new_row < ROWS and
            0 <= new_col < COLS and
            not self.layout_manager.is_wall(new_row, new_col)):
            self.row = new_row
            self.col = new_col

            # Collect pellet
            if self.layout_manager.collect_pellet(new_row, new_col):
                self.score += 10

class Ghost:
    def __init__(self, layout_manager):
        self.row = 7
        self.col = 7
        self.layout_manager = layout_manager

    def move(self, pacman):
        # Only move if score is high enough
        if pacman.score < GHOST_ACTIVATION_SCORE:
            return

        # Simple ghost AI that tries to move toward Pacman
        moves = [[-1, 0], [1, 0], [0, -1], [0, 1]]
        best_move = None
        min_distance = float('inf')

        for move in moves:
            new_row = self.row + move[0]
            new_col = self.col + move[1]

            if (0 <= new_row < ROWS and
                0 <= new_col < COLS and
                not self.layout_manager.is_wall(new_row, new_col)):
                # Calculate distance to Pacman
                distance = abs(new_row - pacman.row) + abs(new_col - pacman.col)
                if distance < min_distance:
                    min_distance = distance
                    best_move = move

        if best_move:
            self.row += best_move[0]
            self.col += best_move[1]

def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Simple Pac-Man")
    clock = pygame.time.Clock()

    # Create layout manager using current layout
    layout_manager = LayoutManager(current_layout)
    
    pacman = Pacman(layout_manager)
    ghost = Ghost(layout_manager)

    running = True
    game_over = False

    while running:
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and not game_over:
                if event.key == pygame.K_UP:
                    pacman.direction = [-1, 0]
                elif event.key == pygame.K_DOWN:
                    pacman.direction = [1, 0]
                elif event.key == pygame.K_LEFT:
                    pacman.direction = [0, -1]
                elif event.key == pygame.K_RIGHT:
                    pacman.direction = [0, 1]
            elif event.type == pygame.MOUSEBUTTONDOWN and game_over:
                # Check if restart button was clicked
                mouse_pos = pygame.mouse.get_pos()
                restart_button = pygame.Rect(WIDTH//2 - 100, HEIGHT//2 + 50, 200, 50)
                if restart_button.collidepoint(mouse_pos):
                    # Reset game state
                    pacman.row = 1
                    pacman.col = 1
                    pacman.direction = [0, 0]
                    pacman.score = 0
                    
                    ghost.row = 7
                    ghost.col = 7
                    
                    # Reset maze layout using LayoutManager
                    layout_manager.reset_layout(current_layout)
                    
                    game_over = False

        if not game_over:
            # Update game state
            pacman.move()
            ghost.move(pacman)

            # Check collision with ghost
            if ghost.row == pacman.row and ghost.col == pacman.col:
                game_over = True

        # Draw everything
        screen.fill(BLACK)

        # Draw maze and pellets using LayoutManager
        colors = {
            'wall': BLUE,
            'pellet': WHITE
        }
        layout_manager.draw(screen, CELL_SIZE, colors)

        # Draw Pacman
        pygame.draw.circle(screen, YELLOW,
                         (pacman.col * CELL_SIZE + CELL_SIZE//2,
                          pacman.row * CELL_SIZE + CELL_SIZE//2),
                         CELL_SIZE//2 - 2)

        # Draw Ghost
        pygame.draw.circle(screen, RED,
                         (ghost.col * CELL_SIZE + CELL_SIZE//2,
                          ghost.row * CELL_SIZE + CELL_SIZE//2),
                         CELL_SIZE//2 - 2)

        # Draw score
        font = pygame.font.Font(None, 36)
        score_text = font.render(f'Score: {pacman.score}', True, WHITE)
        screen.blit(score_text, (10, 10))

        # Draw warning message when ghost is about to activate
        if pacman.score < GHOST_ACTIVATION_SCORE:
            points_needed = GHOST_ACTIVATION_SCORE - pacman.score
            font = pygame.font.Font(None, 36)
            warning_text = font.render(f'Ghost activates in {points_needed} points!', True, WHITE)
            screen.blit(warning_text,
                       (WIDTH//2 - warning_text.get_width()//2,
                        HEIGHT - 40))

        # Draw game over
        if game_over:
            font = pygame.font.Font(None, 74)
            game_over_text = font.render('Game Over!', True, WHITE)
            screen.blit(game_over_text,
                       (WIDTH//2 - game_over_text.get_width()//2,
                        HEIGHT//2 - game_over_text.get_height()//2))
            
            # Draw restart button
            restart_button = pygame.Rect(WIDTH//2 - 100, HEIGHT//2 + 50, 200, 50)
            pygame.draw.rect(screen, YELLOW, restart_button)
            pygame.draw.rect(screen, BLACK, restart_button, 2)
            
            font = pygame.font.Font(None, 36)
            restart_text = font.render('Restart Game', True, BLACK)
            screen.blit(restart_text,
                       (restart_button.x + restart_button.width//2 - restart_text.get_width()//2,
                        restart_button.y + restart_button.height//2 - restart_text.get_height()//2))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()
