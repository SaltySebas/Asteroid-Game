import random
import math
from enum import Enum
from objects.game_object import GameObject, PYGAME_AVAILABLE
from utils.vector2 import Vector2
from config import (
    LARGE_ASTEROID_SIZE, MEDIUM_ASTEROID_SIZE, SMALL_ASTEROID_SIZE,
    ASTEROID_MIN_SPEED, ASTEROID_MAX_SPEED, WHITE,
    LARGE_ASTEROID_POINTS, MEDIUM_ASTEROID_POINTS, SMALL_ASTEROID_POINTS,
    SCREEN_WIDTH, SCREEN_HEIGHT
)

if PYGAME_AVAILABLE:
    import pygame


class AsteroidSize(Enum):
    """Enumeration for asteroid sizes."""
    LARGE = "large"
    MEDIUM = "medium"
    SMALL = "small"


class Asteroid(GameObject):
    """Asteroid object with size variants, random movement, and fragmentation mechanics."""
    
    def __init__(self, position=None, velocity=None, size=AsteroidSize.LARGE, rotation=None):
        """
        Initialize an asteroid.
        
        Args:
            position (Vector2): Starting position (defaults to random edge position)
            velocity (Vector2): Starting velocity (defaults to random velocity)
            size (AsteroidSize): Size of the asteroid
            rotation (float): Starting rotation in degrees (defaults to random)
        """
        # Set radius based on size
        radius_map = {
            AsteroidSize.LARGE: LARGE_ASTEROID_SIZE,
            AsteroidSize.MEDIUM: MEDIUM_ASTEROID_SIZE,
            AsteroidSize.SMALL: SMALL_ASTEROID_SIZE
        }
        
        # Generate random position if not provided
        if position is None:
            position = self._generate_random_edge_position(radius_map[size])
        
        # Generate random velocity if not provided
        if velocity is None:
            velocity = self._generate_random_velocity()
        
        # Generate random rotation if not provided
        if rotation is None:
            rotation = random.uniform(0, 360)
        
        super().__init__(position, velocity, rotation, radius_map[size])
        
        # Asteroid-specific properties
        self.size = size
        self.angular_velocity = random.uniform(-2.0, 2.0)  # Rotation speed in degrees per frame
        self.points_value = self._get_points_value()
        
        # Visual properties for irregular shape
        self.shape_vertices = self._generate_shape_vertices()
    
    def update(self, dt):
        """
        Update the asteroid's state including rotation.
        
        Args:
            dt (float): Delta time in seconds since last update
        """
        if not self.active:
            return
        
        # Update rotation
        self.rotation += self.angular_velocity * dt * 60  # Scale for frame-rate independence
        self.rotation = self.rotation % 360
        
        # Update position (parent class handles screen wrapping)
        super().update(dt)
    
    def break_apart(self):
        """
        Break the asteroid into smaller fragments.
        
        Returns:
            list: List of new smaller Asteroid objects, empty if asteroid is already small
        """
        if self.size == AsteroidSize.SMALL:
            # Small asteroids don't break apart further, but still get destroyed
            self.destroy()
            return []
        
        # Determine new size
        new_size = AsteroidSize.MEDIUM if self.size == AsteroidSize.LARGE else AsteroidSize.SMALL
        
        # Create 2-3 fragments
        num_fragments = random.randint(2, 3)
        fragments = []
        
        for i in range(num_fragments):
            # Calculate fragment position with slight offset
            offset_angle = (360 / num_fragments) * i + random.uniform(-30, 30)
            offset_distance = self.radius * 0.3
            offset = Vector2.from_angle(offset_angle, offset_distance)
            fragment_position = self.position + offset
            
            # Calculate fragment velocity (inherit some parent velocity + random component)
            base_velocity = self.velocity * 0.5  # Inherit half of parent velocity
            random_velocity = Vector2.from_angle(
                random.uniform(0, 360),
                random.uniform(ASTEROID_MIN_SPEED, ASTEROID_MAX_SPEED)
            )
            fragment_velocity = base_velocity + random_velocity
            
            # Create fragment
            fragment = Asteroid(
                position=fragment_position,
                velocity=fragment_velocity,
                size=new_size,
                rotation=random.uniform(0, 360)
            )
            fragments.append(fragment)
        
        # Mark this asteroid as destroyed
        self.destroy()
        
        return fragments
    
    def get_break_fragments(self):
        """
        Get the fragments this asteroid would create when broken (without actually breaking it).
        
        Returns:
            list: List of fragment data dictionaries
        """
        if self.size == AsteroidSize.SMALL:
            return []
        
        new_size = AsteroidSize.MEDIUM if self.size == AsteroidSize.LARGE else AsteroidSize.SMALL
        num_fragments = random.randint(2, 3)
        
        fragments_data = []
        for i in range(num_fragments):
            offset_angle = (360 / num_fragments) * i + random.uniform(-30, 30)
            offset_distance = self.radius * 0.3
            offset = Vector2.from_angle(offset_angle, offset_distance)
            
            fragments_data.append({
                'size': new_size,
                'position_offset': offset,
                'velocity_factor': 0.5
            })
        
        return fragments_data
    
    def render(self, screen):
        """
        Render the asteroid to the screen with irregular shape.
        
        Args:
            screen (pygame.Surface): The screen surface to render to
        """
        if not self.active or not PYGAME_AVAILABLE or not hasattr(pygame, 'draw'):
            return
        
        # Calculate rotated vertices
        rotated_vertices = []
        for vertex in self.shape_vertices:
            # Rotate vertex around center
            rotated_vertex = vertex.rotate(self.rotation)
            screen_pos = self.position + rotated_vertex
            rotated_vertices.append((int(screen_pos.x), int(screen_pos.y)))
        
        # Draw asteroid outline
        if len(rotated_vertices) >= 3:
            pygame.draw.polygon(screen, WHITE, rotated_vertices, 2)
    
    def _generate_random_edge_position(self, radius):
        """
        Generate a random position at the edge of the screen.
        
        Args:
            radius (float): Asteroid radius for proper positioning
            
        Returns:
            Vector2: Random edge position
        """
        edge = random.randint(0, 3)  # 0=top, 1=right, 2=bottom, 3=left
        
        if edge == 0:  # Top edge
            return Vector2(random.uniform(0, SCREEN_WIDTH), -radius)
        elif edge == 1:  # Right edge
            return Vector2(SCREEN_WIDTH + radius, random.uniform(0, SCREEN_HEIGHT))
        elif edge == 2:  # Bottom edge
            return Vector2(random.uniform(0, SCREEN_WIDTH), SCREEN_HEIGHT + radius)
        else:  # Left edge
            return Vector2(-radius, random.uniform(0, SCREEN_HEIGHT))
    
    def _generate_random_velocity(self):
        """
        Generate a random velocity vector.
        
        Returns:
            Vector2: Random velocity within speed limits
        """
        angle = random.uniform(0, 360)
        speed = random.uniform(ASTEROID_MIN_SPEED, ASTEROID_MAX_SPEED)
        return Vector2.from_angle(angle, speed)
    
    def _get_points_value(self):
        """
        Get the point value for destroying this asteroid.
        
        Returns:
            int: Points awarded for destroying this asteroid
        """
        points_map = {
            AsteroidSize.LARGE: LARGE_ASTEROID_POINTS,
            AsteroidSize.MEDIUM: MEDIUM_ASTEROID_POINTS,
            AsteroidSize.SMALL: SMALL_ASTEROID_POINTS
        }
        return points_map[self.size]
    
    def _generate_shape_vertices(self):
        """
        Generate vertices for an irregular asteroid shape.
        
        Returns:
            list: List of Vector2 vertices relative to center
        """
        num_vertices = random.randint(8, 12)  # Irregular shape with 8-12 vertices
        vertices = []
        
        for i in range(num_vertices):
            angle = (360 / num_vertices) * i
            # Add some randomness to the radius for irregular shape
            radius_variation = random.uniform(0.7, 1.0)
            vertex_radius = self.radius * radius_variation
            
            vertex = Vector2.from_angle(angle, vertex_radius)
            vertices.append(vertex)
        
        return vertices
    
    def get_size_name(self):
        """
        Get the string name of the asteroid size.
        
        Returns:
            str: Size name ("large", "medium", or "small")
        """
        return self.size.value
    
    def is_large(self):
        """Check if this is a large asteroid."""
        return self.size == AsteroidSize.LARGE
    
    def is_medium(self):
        """Check if this is a medium asteroid."""
        return self.size == AsteroidSize.MEDIUM
    
    def is_small(self):
        """Check if this is a small asteroid."""
        return self.size == AsteroidSize.SMALL
    
    def __repr__(self):
        return f"Asteroid({self.size.value}, pos={self.position}, vel={self.velocity})"


class AsteroidField:
    """Manager class for handling multiple asteroids with spawning and wave management."""
    
    def __init__(self, max_asteroids=20):
        """
        Initialize the asteroid field.
        
        Args:
            max_asteroids (int): Maximum number of asteroids allowed
        """
        self.asteroids = []
        self.max_asteroids = max_asteroids
        self.wave_number = 1
    
    def spawn_wave(self, num_large_asteroids=None):
        """
        Spawn a new wave of asteroids.
        
        Args:
            num_large_asteroids (int): Number of large asteroids to spawn
                                     (defaults to wave_number + 3)
        """
        if num_large_asteroids is None:
            num_large_asteroids = min(self.wave_number + 3, 8)  # Cap at 8 large asteroids
        
        self.clear_all()  # Clear existing asteroids
        
        for _ in range(num_large_asteroids):
            if len(self.asteroids) < self.max_asteroids:
                asteroid = Asteroid(size=AsteroidSize.LARGE)
                self.asteroids.append(asteroid)
    
    def add_asteroid(self, asteroid):
        """
        Add an asteroid to the field.
        
        Args:
            asteroid (Asteroid): Asteroid to add
            
        Returns:
            bool: True if added successfully, False if at capacity
        """
        if len(self.asteroids) >= self.max_asteroids:
            return False
        
        self.asteroids.append(asteroid)
        return True
    
    def break_asteroid(self, asteroid):
        """
        Break an asteroid and add its fragments to the field.
        
        Args:
            asteroid (Asteroid): Asteroid to break
            
        Returns:
            list: List of fragment asteroids created
        """
        fragments = asteroid.break_apart()
        
        # Add fragments to the field (up to capacity)
        added_fragments = []
        for fragment in fragments:
            if self.add_asteroid(fragment):
                added_fragments.append(fragment)
        
        return added_fragments
    
    def update(self, dt):
        """
        Update all asteroids and remove inactive ones.
        
        Args:
            dt (float): Delta time in seconds
        """
        # Update all asteroids
        for asteroid in self.asteroids:
            asteroid.update(dt)
        
        # Remove inactive asteroids
        self.asteroids = [a for a in self.asteroids if a.is_active()]
    
    def render(self, screen):
        """
        Render all active asteroids.
        
        Args:
            screen (pygame.Surface): The screen surface to render to
        """
        for asteroid in self.asteroids:
            asteroid.render(screen)
    
    def get_active_asteroids(self):
        """
        Get list of all active asteroids.
        
        Returns:
            list: List of active Asteroid objects
        """
        return [a for a in self.asteroids if a.is_active()]
    
    def get_count(self):
        """
        Get the current number of active asteroids.
        
        Returns:
            int: Number of active asteroids
        """
        return len(self.get_active_asteroids())
    
    def is_wave_complete(self):
        """
        Check if the current wave is complete (no asteroids remaining).
        
        Returns:
            bool: True if no active asteroids remain
        """
        return self.get_count() == 0
    
    def advance_wave(self):
        """Advance to the next wave."""
        self.wave_number += 1
        self.spawn_wave()
    
    def clear_all(self):
        """Remove all asteroids."""
        self.asteroids.clear()
    
    def get_asteroids_by_size(self, size):
        """
        Get asteroids of a specific size.
        
        Args:
            size (AsteroidSize): Size to filter by
            
        Returns:
            list: List of asteroids of the specified size
        """
        return [a for a in self.get_active_asteroids() if a.size == size]
    
    def get_total_points_value(self):
        """
        Get the total point value of all active asteroids.
        
        Returns:
            int: Total points that could be earned
        """
        return sum(asteroid.points_value for asteroid in self.get_active_asteroids())
    
    def spawn_asteroid_at_position(self, position, size=AsteroidSize.LARGE, velocity=None):
        """
        Spawn an asteroid at a specific position (useful for testing).
        
        Args:
            position (Vector2): Position to spawn asteroid
            size (AsteroidSize): Size of asteroid
            velocity (Vector2): Velocity of asteroid (optional)
            
        Returns:
            Asteroid: Created asteroid, or None if at capacity
        """
        if len(self.asteroids) >= self.max_asteroids:
            return None
        
        asteroid = Asteroid(position=position, velocity=velocity, size=size)
        self.asteroids.append(asteroid)
        return asteroid