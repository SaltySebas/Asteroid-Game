try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False
    # Mock pygame.Rect for testing
    class MockRect:
        def __init__(self, x, y, width, height):
            self.x = x
            self.y = y
            self.width = width
            self.height = height
    
    class MockPygame:
        Rect = MockRect
    
    pygame = MockPygame()

from utils.vector2 import Vector2
from config import SCREEN_WIDTH, SCREEN_HEIGHT


class GameObject:
    """Base class for all game objects with position, velocity, and collision detection."""
    
    def __init__(self, position=None, velocity=None, rotation=0.0, radius=10.0):
        """
        Initialize a game object.
        
        Args:
            position (Vector2): Starting position (defaults to center of screen)
            velocity (Vector2): Starting velocity (defaults to zero)
            rotation (float): Starting rotation in degrees
            radius (float): Collision radius for circular collision detection
        """
        self.position = position if position else Vector2(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.velocity = velocity if velocity else Vector2.zero()
        self.rotation = rotation
        self.radius = radius
        self.active = True  # Whether this object should be updated and rendered
    
    def update(self, dt):
        """
        Update the game object's state.
        
        Args:
            dt (float): Delta time in seconds since last update
        """
        if not self.active:
            return
        
        # Update position based on velocity
        self.position = self.position + self.velocity * dt
        
        # Handle screen wrapping
        self._wrap_around_screen()
    
    def render(self, screen):
        """
        Render the game object to the screen.
        
        Args:
            screen (pygame.Surface): The screen surface to render to
        """
        if not self.active:
            return
        
        # Default rendering - draw a white circle
        # Subclasses should override this method
        if PYGAME_AVAILABLE and hasattr(pygame, 'draw'):
            pygame.draw.circle(screen, (255, 255, 255), 
                             (int(self.position.x), int(self.position.y)), 
                             int(self.radius), 1)
    
    def get_bounds(self):
        """
        Get the bounding rectangle of this object.
        
        Returns:
            pygame.Rect: Bounding rectangle
        """
        return pygame.Rect(
            self.position.x - self.radius,
            self.position.y - self.radius,
            self.radius * 2,
            self.radius * 2
        )
    
    def destroy(self):
        """Mark this object as inactive for removal."""
        self.active = False
    
    def is_active(self):
        """Check if this object is active."""
        return self.active
    
    def _wrap_around_screen(self):
        """Handle screen wrapping for position."""
        # Wrap horizontally
        if self.position.x < -self.radius:
            self.position.x = SCREEN_WIDTH + self.radius
        elif self.position.x > SCREEN_WIDTH + self.radius:
            self.position.x = -self.radius
        
        # Wrap vertically
        if self.position.y < -self.radius:
            self.position.y = SCREEN_HEIGHT + self.radius
        elif self.position.y > SCREEN_HEIGHT + self.radius:
            self.position.y = -self.radius
    
    def get_forward_vector(self):
        """
        Get the forward direction vector based on current rotation.
        
        Returns:
            Vector2: Unit vector pointing in the forward direction
        """
        return Vector2.from_angle(self.rotation)
    
    def distance_to(self, other):
        """
        Calculate distance to another game object.
        
        Args:
            other (GameObject): The other game object
            
        Returns:
            float: Distance between object centers
        """
        return self.position.distance_to(other.position)
    
    def __repr__(self):
        return f"{self.__class__.__name__}(pos={self.position}, vel={self.velocity}, rot={self.rotation:.1f}°)"