import pygame
import random
from layout_manager import LayoutManager
from layouts import ORIGINAL_LAYOUT, LAYOUT2, LAYOUT3, LAYOUT4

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
# Options: ORIGINAL_LAYOUT, LAYOUT2, LAYOUT3, LAYOUT4
current_layout = ORIGINAL_LAYOUT
layout_names = {
    'original': 'Original Layout',
    'layout2': 'Layout 2', 
    'layout3': 'Layout 3',
    'layout4': 'Layout 4 (Top Open)'
}

class Pacman:
    def __init__(self, layout_manager):
        self.row = 1
        self.col = 1
        self.direction = [0, 0]
        self.buffered_direction = [0, 0]  # Store buffered input direction
        self.score = 0
        self.layout_manager = layout_manager

    def is_intersection(self):
        """Check if current position is an intersection (can move in multiple directions)."""
        valid_moves = 0
        moves = [[-1, 0], [1, 0], [0, -1], [0, 1]]
        
        for move in moves:
            new_row = self.row + move[0]
            new_col = self.col + move[1]
            if (0 <= new_row < ROWS and
                0 <= new_col < COLS and
                not self.layout_manager.is_wall(new_row, new_col)):
                valid_moves += 1
        
        return valid_moves > 2

    def move(self):
        # Check if we're at an intersection and have a buffered direction
        if self.is_intersection() and self.buffered_direction != [0, 0]:
            # Try to use buffered direction if it's valid
            new_row = self.row + self.buffered_direction[0]
            new_col = self.col + self.buffered_direction[1]
            
            if (0 <= new_row < ROWS and
                0 <= new_col < COLS and
                not self.layout_manager.is_wall(new_row, new_col)):
                self.direction = self.buffered_direction[:]
                self.buffered_direction = [0, 0]  # Clear buffer after using
            else:
                # Buffered direction is invalid, clear it
                self.buffered_direction = [0, 0]

        # Move in current direction
        new_row = self.row + self.direction[0]
        new_col = self.col + self.direction[1]

        # Check for wrap-around at edges
        if new_row < 0 or new_row >= ROWS or new_col < 0 or new_col >= COLS:
            # Wrap around to opposite edge
            new_row = new_row % ROWS
            new_col = new_col % COLS
            
            # Check if the wrapped position is valid (not a wall)
            if not self.layout_manager.is_wall(new_row, new_col):
                self.row = new_row
                self.col = new_col
                
                # Collect pellet if present
                if self.layout_manager.collect_pellet(new_row, new_col):
                    self.score += 10
        elif not self.layout_manager.is_wall(new_row, new_col):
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
        self.chase_counter = 0  # Track how many turns ghost has chased Pacman
        self.last_direction = [0, 0]  # Track last movement direction

    def move(self, pacman):
        # Only move if score is high enough
        if pacman.score < GHOST_ACTIVATION_SCORE:
            return

        # Get all valid moves
        moves = [[-1, 0], [1, 0], [0, -1], [0, 1]]
        valid_moves = []
        
        for move in moves:
            new_row = self.row + move[0]
            new_col = self.col + move[1]
            
            if (0 <= new_row < ROWS and
                0 <= new_col < COLS and
                not self.layout_manager.is_wall(new_row, new_col)):
                valid_moves.append(move)

        if not valid_moves:
            return

        # Calculate distances to Pacman for all valid moves
        move_distances = []
        for move in valid_moves:
            new_row = self.row + move[0]
            new_col = self.col + move[1]
            distance = abs(new_row - pacman.row) + abs(new_col - pacman.col)
            move_distances.append((move, distance))

        # Sort moves by distance (closest first)
        move_distances.sort(key=lambda x: x[1])

        # Add randomness to ghost movement
        # If ghost has been chasing for several turns, add random behavior
        if self.chase_counter > 3 and len(valid_moves) > 1:
            # Random chance to make a random turn instead of chasing
            if random.random() < 0.3:  # 30% chance to make random move
                # Choose a random move that's not directly toward Pacman
                non_chase_moves = [move for move in valid_moves if move != move_distances[0][0]]
                if non_chase_moves:
                    chosen_move = random.choice(non_chase_moves)
                    self.chase_counter = 0  # Reset counter after random move
                else:
                    chosen_move = move_distances[0][0]  # Fall back to chasing
                    self.chase_counter += 1
            else:
                chosen_move = move_distances[0][0]  # Continue chasing
                self.chase_counter += 1
        else:
            # Normal chasing behavior
            chosen_move = move_distances[0][0]
            self.chase_counter += 1

        # Update position with wrap-around
        new_row = self.row + chosen_move[0]
        new_col = self.col + chosen_move[1]
        
        # Check for wrap-around at edges
        if new_row < 0 or new_row >= ROWS or new_col < 0 or new_col >= COLS:
            # Wrap around to opposite edge
            new_row = new_row % ROWS
            new_col = new_col % COLS
            
            # Check if the wrapped position is valid (not a wall)
            if not self.layout_manager.is_wall(new_row, new_col):
                self.row = new_row
                self.col = new_col
        elif not self.layout_manager.is_wall(new_row, new_col):
            self.row = new_row
            self.col = new_col
        
        self.last_direction = chosen_move

def main():
    global current_layout
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Simple Pac-Man")
    clock = pygame.time.Clock()

    # Create layout manager using current layout
    layout_manager = LayoutManager(current_layout)
    
    pacman = Pacman(layout_manager)
    ghost = Ghost(layout_manager)

    # Layout selection button
    layout_button = pygame.Rect(WIDTH//2 - 100, 10, 200, 40)
    
    # Game state tracking
    game_started = False  # Track if player has started moving
    running = True
    game_over = False

    while running:
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and not game_over:
                if event.key == pygame.K_UP:
                    new_row = pacman.row - 1
                    new_col = pacman.col
                    # Check if direction is immediately valid
                    if (0 <= new_row < ROWS and 0 <= new_col < COLS and 
                        not pacman.layout_manager.is_wall(new_row, new_col)):
                        pacman.direction = [-1, 0]
                    else:
                        pacman.buffered_direction = [-1, 0]
                elif event.key == pygame.K_DOWN:
                    new_row = pacman.row + 1
                    new_col = pacman.col
                    # Check if direction is immediately valid
                    if (0 <= new_row < ROWS and 0 <= new_col < COLS and 
                        not pacman.layout_manager.is_wall(new_row, new_col)):
                        pacman.direction = [1, 0]
                    else:
                        pacman.buffered_direction = [1, 0]
                elif event.key == pygame.K_LEFT:
                    new_row = pacman.row
                    new_col = pacman.col - 1
                    # Check if direction is immediately valid
                    if (0 <= new_row < ROWS and 0 <= new_col < COLS and 
                        not pacman.layout_manager.is_wall(new_row, new_col)):
                        pacman.direction = [0, -1]
                    else:
                        pacman.buffered_direction = [0, -1]
                elif event.key == pygame.K_RIGHT:
                    new_row = pacman.row
                    new_col = pacman.col + 1
                    # Check if direction is immediately valid
                    if (0 <= new_row < ROWS and 0 <= new_col < COLS and 
                        not pacman.layout_manager.is_wall(new_row, new_col)):
                        pacman.direction = [0, 1]
                    else:
                        pacman.buffered_direction = [0, 1]
            elif event.type == pygame.MOUSEBUTTONDOWN and game_over:
                # Check if restart button was clicked
                mouse_pos = pygame.mouse.get_pos()
                restart_button = pygame.Rect(WIDTH//2 - 100, HEIGHT//2 + 50, 200, 50)
                if restart_button.collidepoint(mouse_pos):
                    # Reset game state
                    pacman.row = 1
                    pacman.col = 1
                    pacman.direction = [0, 0]
                    pacman.buffered_direction = [0, 0]  # Clear buffered input
                    pacman.score = 0
                    
                    ghost.row = 7
                    ghost.col = 7
                    ghost.chase_counter = 0  # Reset ghost state
                    ghost.last_direction = [0, 0]
                    
                    # Reset maze layout using LayoutManager
                    layout_manager.reset_layout(current_layout)
                    
                    game_over = False
            elif event.type == pygame.MOUSEBUTTONDOWN and not game_started and not game_over:
                # Check if layout selection button was clicked
                mouse_pos = pygame.mouse.get_pos()
                if layout_button.collidepoint(mouse_pos):
                    # Cycle through layouts
                    if current_layout is ORIGINAL_LAYOUT:
                        current_layout = LAYOUT2
                    elif current_layout is LAYOUT2:
                        current_layout = LAYOUT3
                    elif current_layout is LAYOUT3:
                        current_layout = LAYOUT4
                    else:
                        current_layout = ORIGINAL_LAYOUT
                    
                    # Update layout manager with new layout
                    layout_manager.reset_layout(current_layout)

        if not game_over:
            # Update game state
            pacman.move()
            ghost.move(pacman)

            # Check if player has started moving (game started)
            if pacman.direction != [0, 0] or pacman.buffered_direction != [0, 0]:
                game_started = True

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

        # Draw layout selection button (only active at beginning)
        if not game_started and not game_over:
            pygame.draw.rect(screen, WHITE, layout_button)
            pygame.draw.rect(screen, BLACK, layout_button, 2)
            
            # Get current layout name
            layout_name = "Unknown"
            if current_layout is ORIGINAL_LAYOUT:
                layout_name = "Original Layout"
            elif current_layout is LAYOUT2:
                layout_name = "Layout 2"
            elif current_layout is LAYOUT3:
                layout_name = "Layout 3"
            elif current_layout is LAYOUT4:
                layout_name = "Layout 4 (Top Open)"
            
            font = pygame.font.Font(None, 24)
            layout_text = font.render(f'Layout: {layout_name}', True, BLACK)
            screen.blit(layout_text,
                       (layout_button.x + layout_button.width//2 - layout_text.get_width()//2,
                        layout_button.y + layout_button.height//2 - layout_text.get_height()//2))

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
