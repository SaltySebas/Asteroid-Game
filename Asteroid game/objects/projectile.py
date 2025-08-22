import time
from objects.game_object import GameObject, PYGAME_AVAILABLE
from utils.vector2 import Vector2
from config import PROJECTILE_SPEED, PROJECTILE_LIFETIME, PROJECTILE_SIZE, WHITE

if PYGAME_AVAILABLE:
    import pygame


class Projectile(GameObject):
    """Projectile fired by the spaceship with straight-line movement and lifetime management."""
    
    def __init__(self, position, velocity=None, rotation=0.0):
        """
        Initialize a projectile.
        
        Args:
            position (Vector2): Starting position
            velocity (Vector2): Starting velocity (defaults to forward movement at PROJECTILE_SPEED)
            rotation (float): Starting rotation in degrees
        """
        # If no velocity provided, create forward velocity based on rotation
        if velocity is None:
            velocity = Vector2.from_angle(rotation, PROJECTILE_SPEED)
        
        super().__init__(position, velocity, rotation, PROJECTILE_SIZE)
        
        # Projectile-specific properties
        self.lifetime = PROJECTILE_LIFETIME
        self.max_lifetime = PROJECTILE_LIFETIME
        self.creation_time = time.time()
        
        # Projectiles don't wrap around screen - they get destroyed at edges
        self.wraps_screen = False
    
    def update(self, dt):
        """
        Update the projectile's state including position and lifetime.
        
        Args:
            dt (float): Delta time in seconds since last update
        """
        if not self.active:
            return
        
        # Update lifetime
        self.lifetime -= dt
        
        # Check if projectile has expired
        if self.lifetime <= 0 or self.is_expired():
            self.destroy()
            return
        
        # Update position based on velocity (no friction for projectiles)
        self.position = self.position + self.velocity * dt
        
        # Check screen boundaries and destroy if outside
        self._check_screen_boundaries()
    
    def is_expired(self):
        """
        Check if the projectile has exceeded its maximum lifetime.
        
        Returns:
            bool: True if projectile should be removed, False otherwise
        """
        current_time = time.time()
        return (current_time - self.creation_time) >= self.max_lifetime
    
    def get_age(self):
        """
        Get the age of the projectile in seconds.
        
        Returns:
            float: Age in seconds since creation
        """
        return time.time() - self.creation_time
    
    def get_lifetime_ratio(self):
        """
        Get the ratio of remaining lifetime (0.0 = expired, 1.0 = just created).
        
        Returns:
            float: Lifetime ratio between 0.0 and 1.0
        """
        if self.max_lifetime <= 0:
            return 0.0
        return max(0.0, self.lifetime / self.max_lifetime)
    
    def render(self, screen):
        """
        Render the projectile to the screen.
        
        Args:
            screen (pygame.Surface): The screen surface to render to
        """
        if not self.active or not PYGAME_AVAILABLE or not hasattr(pygame, 'draw'):
            return
        
        # Calculate alpha based on remaining lifetime for fade effect
        lifetime_ratio = self.get_lifetime_ratio()
        alpha = int(255 * lifetime_ratio)
        color = (alpha, alpha, alpha)  # White fading to black
        
        # Draw projectile as a small circle
        pygame.draw.circle(screen, color, 
                         (int(self.position.x), int(self.position.y)), 
                         int(self.radius))
        
        # Optional: Draw a small trail effect
        if lifetime_ratio > 0.5:  # Only draw trail for newer projectiles
            trail_pos = self.position - self.velocity.normalize() * (self.radius * 2)
            trail_alpha = int(alpha * 0.5)
            trail_color = (trail_alpha, trail_alpha, trail_alpha)
            pygame.draw.circle(screen, trail_color,
                             (int(trail_pos.x), int(trail_pos.y)),
                             int(self.radius * 0.5))
    
    def _check_screen_boundaries(self):
        """Check if projectile is outside screen boundaries and destroy if so."""
        from config import SCREEN_WIDTH, SCREEN_HEIGHT
        
        margin = self.radius * 2  # Small margin to ensure projectile is fully off-screen
        
        if (self.position.x < -margin or 
            self.position.x > SCREEN_WIDTH + margin or
            self.position.y < -margin or 
            self.position.y > SCREEN_HEIGHT + margin):
            self.destroy()
    
    def get_remaining_distance(self):
        """
        Calculate approximate remaining distance the projectile will travel.
        
        Returns:
            float: Remaining distance in pixels
        """
        speed = self.velocity.magnitude()
        return speed * self.lifetime
    
    def will_hit_position(self, target_position, tolerance=5.0):
        """
        Check if the projectile will pass close to a target position.
        
        Args:
            target_position (Vector2): Target position to check
            tolerance (float): Distance tolerance in pixels
            
        Returns:
            bool: True if projectile will pass within tolerance of target
        """
        if self.velocity.magnitude() == 0:
            return False
        
        # Calculate closest point on projectile's path to target
        to_target = target_position - self.position
        velocity_normalized = self.velocity.normalize()
        
        # Project target vector onto velocity vector
        projection_length = to_target.dot(velocity_normalized)
        
        # If projection is negative, target is behind projectile
        if projection_length < 0:
            return False
        
        # Calculate closest point on path
        closest_point = self.position + velocity_normalized * projection_length
        
        # Check if closest point is within tolerance
        distance_to_closest = target_position.distance_to(closest_point)
        
        # Also check if projectile will reach this point before expiring
        time_to_closest = projection_length / self.velocity.magnitude()
        
        return distance_to_closest <= tolerance and time_to_closest <= self.lifetime
    
    @staticmethod
    def create_from_spaceship(spaceship):
        """
        Create a projectile fired from a spaceship.
        
        Args:
            spaceship: Spaceship object that's firing
            
        Returns:
            Projectile: New projectile instance, or None if spaceship can't fire
        """
        projectile_data = spaceship.fire_projectile()
        if projectile_data is None:
            return None
        
        return Projectile(
            position=projectile_data['position'],
            velocity=projectile_data['velocity'],
            rotation=projectile_data['rotation']
        )
    
    def __repr__(self):
        return f"Projectile(pos={self.position}, vel={self.velocity}, lifetime={self.lifetime:.2f}s)"


class ProjectileManager:
    """Manager class for handling multiple projectiles with automatic cleanup."""
    
    def __init__(self, max_projectiles=10):
        """
        Initialize the projectile manager.
        
        Args:
            max_projectiles (int): Maximum number of projectiles allowed
        """
        self.projectiles = []
        self.max_projectiles = max_projectiles
    
    def add_projectile(self, projectile):
        """
        Add a projectile to the manager.
        
        Args:
            projectile (Projectile): Projectile to add
            
        Returns:
            bool: True if added successfully, False if at maximum capacity
        """
        if len(self.projectiles) >= self.max_projectiles:
            return False
        
        self.projectiles.append(projectile)
        return True
    
    def fire_from_spaceship(self, spaceship):
        """
        Attempt to fire a projectile from a spaceship.
        
        Args:
            spaceship: Spaceship object that's firing
            
        Returns:
            bool: True if projectile was fired, False otherwise
        """
        if len(self.projectiles) >= self.max_projectiles:
            return False
        
        projectile = Projectile.create_from_spaceship(spaceship)
        if projectile is None:
            return False
        
        self.projectiles.append(projectile)
        return True
    
    def update(self, dt):
        """
        Update all projectiles and remove expired ones.
        
        Args:
            dt (float): Delta time in seconds
        """
        # Update all projectiles
        for projectile in self.projectiles:
            projectile.update(dt)
        
        # Remove inactive projectiles
        self.projectiles = [p for p in self.projectiles if p.is_active()]
    
    def render(self, screen):
        """
        Render all active projectiles.
        
        Args:
            screen (pygame.Surface): The screen surface to render to
        """
        for projectile in self.projectiles:
            projectile.render(screen)
    
    def get_active_projectiles(self):
        """
        Get list of all active projectiles.
        
        Returns:
            list: List of active Projectile objects
        """
        return [p for p in self.projectiles if p.is_active()]
    
    def clear_all(self):
        """Remove all projectiles."""
        self.projectiles.clear()
    
    def get_count(self):
        """
        Get the current number of projectiles.
        
        Returns:
            int: Number of active projectiles
        """
        return len([p for p in self.projectiles if p.is_active()])
    
    def can_fire(self):
        """
        Check if more projectiles can be fired.
        
        Returns:
            bool: True if under maximum capacity
        """
        return self.get_count() < self.max_projectiles