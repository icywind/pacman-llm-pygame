import pygame

class LayoutManager:
    """Manages the maze layout, pellets, and drawing logic."""
    
    # Constants
    WALL = 1
    PELLET = 0
    EMPTY = 2
    
    def __init__(self, layout_data):
        """
        Initialize the LayoutManager with layout data.
        
        Args:
            layout_data: 2D list representing the maze layout
        """
        self.layout = [row[:] for row in layout_data]  # Deep copy to avoid modifying original
        self.rows = len(layout_data)
        self.cols = len(layout_data[0]) if layout_data else 0
        self.pellet_count = self._count_pellets()
    
    def _count_pellets(self):
        """Count the number of pellets in the layout."""
        count = 0
        for row in self.layout:
            for cell in row:
                if cell == self.PELLET:
                    count += 1
        return count
    
    def is_wall(self, row, col):
        """Check if a position is a wall."""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.layout[row][col] == self.WALL
        return True  # Out of bounds treated as wall
    
    def is_pellet(self, row, col):
        """Check if a position contains a pellet."""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.layout[row][col] == self.PELLET
        return False
    
    def collect_pellet(self, row, col):
        """Collect a pellet at the given position."""
        if self.is_pellet(row, col):
            self.layout[row][col] = self.EMPTY
            self.pellet_count -= 1
            return True
        return False
    
    def has_pellets(self):
        """Check if there are any pellets left."""
        return self.pellet_count > 0
    
    def reset_layout(self, layout_data):
        """Reset the layout to the original state."""
        self.layout = [row[:] for row in layout_data]
        self.pellet_count = self._count_pellets()
    
    def draw(self, screen, cell_size, colors):
        """
        Draw the maze layout, walls, and remaining pellets.
        
        Args:
            screen: Pygame screen surface
            cell_size: Size of each cell in pixels
            colors: Dictionary containing color definitions
        """
        for row in range(self.rows):
            for col in range(self.cols):
                x = col * cell_size
                y = row * cell_size
                
                if self.layout[row][col] == self.WALL:
                    pygame.draw.rect(screen, colors['wall'],
                                   (x, y, cell_size, cell_size))
                elif self.layout[row][col] == self.PELLET:
                    pygame.draw.circle(screen, colors['pellet'],
                                     (x + cell_size//2, y + cell_size//2),
                                     cell_size//8)