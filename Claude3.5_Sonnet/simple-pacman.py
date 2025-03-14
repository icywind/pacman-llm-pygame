import pygame
import argparse
import sys  # Import sys for exiting the program
import random  # Import random for random movement

# Initialize Pygame
pygame.init()

# Constants
CELL_SIZE = 40
COLS = 15
ROWS = 15
WIDTH = COLS * CELL_SIZE
HEIGHT = ROWS * CELL_SIZE
FPS = 60
GHOST_ACTIVATION_SCORE = 100

PACMAN_SPEED = 200  # Speed of Pacman

# Colors
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)

# Maze layouts (1: wall, 0: path with pellet, 2: empty path)
LAYOUTS = {
    "classic": [  # Original simplified layout
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
        [1,0,0,0,0,0,1,0,0,0,0,0,0,0,1],
        [1,0,1,1,1,0,1,0,1,1,1,1,1,0,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,1,0,1,1,1,1,1,1,1,0,1,0,1],
        [1,0,1,0,0,0,0,0,0,0,0,0,1,0,1],
        [1,0,1,1,1,1,0,1,0,1,1,1,1,0,1],
        [1,0,0,0,0,0,0,1,0,0,0,0,0,0,1],
        [1,0,1,1,1,1,0,1,0,1,1,1,1,0,1],
        [1,0,1,0,0,0,0,0,0,0,0,0,1,0,1],
        [1,0,1,0,1,1,1,1,1,1,1,0,1,0,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,1,1,1,0,1,0,1,1,1,1,1,0,1],
        [1,0,0,0,0,0,1,0,0,0,0,0,0,0,1],
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
    ],
    "tunnels": [  # Layout with side tunnels
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
        [1,0,0,0,1,0,0,0,0,0,0,1,0,0,1],
        [1,0,1,0,0,0,1,1,1,1,0,0,0,1,1],
        [0,0,1,1,1,0,0,0,0,0,0,1,0,0,0],
        [1,0,0,0,1,1,1,0,1,1,1,1,0,1,1],
        [1,1,1,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,0,0,1,1,0,1,0,1,1,1,0,1,1],
        [1,0,1,0,0,1,0,1,0,1,0,0,0,0,1],
        [1,0,1,1,0,0,0,0,0,0,0,1,1,0,1],
        [1,0,0,1,1,1,0,1,0,1,1,1,0,0,1],
        [1,1,0,0,0,0,0,1,0,0,0,0,0,1,1],
        [0,0,0,1,1,1,0,0,0,1,1,1,0,0,0],
        [1,1,0,0,0,1,1,1,1,1,0,0,0,1,1],
        [1,0,0,1,0,0,0,0,0,0,0,1,0,0,1],
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
    ],
    "maze": [  # More maze-like layout
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,1,1,1,1,0,1,0,1,1,1,1,0,1],
        [1,0,1,0,0,0,0,1,0,0,0,0,1,0,1],
        [1,0,1,0,1,1,1,1,1,1,1,0,1,0,1],
        [1,0,1,0,0,0,0,0,0,0,0,0,1,0,1],
        [1,0,0,0,1,1,1,0,1,1,1,0,0,0,1],
        [1,0,1,0,1,0,0,0,0,0,1,0,1,0,1],
        [1,0,1,0,1,0,1,1,1,0,1,0,1,0,1],
        [1,0,1,0,1,0,0,0,0,0,1,0,1,0,1],
        [1,0,1,0,1,1,1,0,1,1,1,0,1,0,1],
        [1,0,1,0,0,0,0,0,0,0,0,0,1,0,1],
        [1,0,1,1,1,1,0,1,0,1,1,1,1,0,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
    ]
}

class Pacman:
    def __init__(self, layout_name):
        # Starting position varies by layout
        if layout_name == "tunnels":
            self.row = 3
            self.col = 2
        else:
            self.row = 1
            self.col = 1
        self.direction = [0, 0]
        self.score = 0

    def move(self, layout):
        new_row = self.row + self.direction[0] 
        new_col = self.col + self.direction[1] 
        
        # Handle tunnel wraparound
        if new_col < 0:
            new_col = COLS - 1
        elif new_col >= COLS:
            new_col = 0
            
        if (0 <= new_row < ROWS and 
            layout[new_row][new_col] != 1):
            self.row = new_row
            self.col = new_col
            
            # Collect pellet
            if layout[self.row][self.col] == 0:
                layout[self.row][self.col] = 2
                self.score += 10

class Ghost:
    def __init__(self, layout_name):
        # Starting position varies by layout
        if layout_name == "tunnels":
            self.row = 7
            self.col = 13
        else:
            self.row = 7
            self.col = 7
        self.chosen_move = [0, 0]
    
    def is_opposite_direction(self, move):
        return [self.chosen_move[0] * -1, self.chosen_move[1] * -1] == move

    def move(self, pacman, layout ):
        # Only move if score is high enough
        if pacman.score < GHOST_ACTIVATION_SCORE:
            return
            
        moves = [[-1, 0], [1, 0], [0, -1], [0, 1]]
        valid_moves = []
        min_distance = float('inf')
        
        for move in moves:
            if self.is_opposite_direction(move):
                continue    
            new_row = self.row + move[0] 
            new_col = self.col + move[1] 
            
            # Handle tunnel wraparound
            if new_col < 0:
                new_col = COLS - 1
            elif new_col >= COLS:
                new_col = 0

            # Check if the new position is valid
            if layout[new_row][new_col] != 1:
                distance = ((new_row - pacman.row) ** 2 + (new_col - pacman.col) ** 2) ** 0.5
                if distance < 3:
                    valid_moves.append(move)  # Add to valid moves if same distance
                elif distance < min_distance:
                    min_distance = distance
                    valid_moves = [move]  # Reset valid moves
                elif distance == min_distance:
                    valid_moves.append(move)

        # Randomly choose a move if there are multiple valid moves
        if valid_moves:
            self.chosen_move = random.choice(valid_moves)
            self.row += self.chosen_move[0]
            self.col += self.chosen_move[1]
        else:
            self.chosen_move = [0, 0]

def main():
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Simple Pac-Man Game')
    parser.add_argument('--layout', choices=['classic', 'tunnels', 'maze'],
                       default='classic', help='Choose maze layout')
    args = parser.parse_args()
    
    # Create a copy of the selected layout
    current_layout = [row[:] for row in LAYOUTS[args.layout]]
    
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(f"Simple Pac-Man - {args.layout.title()} Layout")
    clock = pygame.time.Clock()
    
    pacman = Pacman(args.layout)
    ghost = Ghost(args.layout)
    
    running = True
    game_over = False
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if not game_over:
                 if event.key == pygame.K_UP:
                    pacman.direction = [-1, 0]
                 elif event.key == pygame.K_DOWN:
                    pacman.direction = [1, 0]
                 elif event.key == pygame.K_LEFT:
                    pacman.direction = [0, -1]
                 elif event.key == pygame.K_RIGHT:
                    pacman.direction = [0, 1]
                elif event.key == pygame.K_ESCAPE:
                    print('Quitting the game...')
                    pygame.quit()
                    exit()  # Exit the program
        
        if not game_over:
            pygame.time.wait(500 - PACMAN_SPEED)
            pacman.move(current_layout)
            ghost.move(pacman, current_layout)
            
            if ghost.row == pacman.row and ghost.col == pacman.col:
                game_over = True
        
        screen.fill(BLACK)
        
        # Draw maze and pellets
        for row in range(ROWS):
            for col in range(COLS):
                x = col * CELL_SIZE
                y = row * CELL_SIZE
                if current_layout[row][col] == 1:
                    pygame.draw.rect(screen, BLUE, 
                                   (x, y, CELL_SIZE, CELL_SIZE))
                elif current_layout[row][col] == 0:
                    pygame.draw.circle(screen, WHITE,
                                     (x + CELL_SIZE//2, y + CELL_SIZE//2),
                                     CELL_SIZE//8)
        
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
        
        # Draw warning message
        if pacman.score < GHOST_ACTIVATION_SCORE:
            points_needed = GHOST_ACTIVATION_SCORE - pacman.score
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
        
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()

if __name__ == "__main__":
    main()
