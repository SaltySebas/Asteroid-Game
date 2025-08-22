"""
Visual effects system for the Asteroids game.
Handles particle effects, explosions, and other visual enhancements.
"""

import random
import math
import time
from utils.vector2 import Vector2
from objects.asteroid import AsteroidSize
from config import WHITE, RED, YELLOW, SCREEN_WIDTH, SCREEN_HEIGHT

try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False


class Particle:
    """Individual particle for visual effects."""
    
    def __init__(self, position, velocity, color, lifetime, size=2):
        """
        Initialize a particle.
        
        Args:
            position (Vector2): Starting position
            velocity (Vector2): Starting velocity
            color (tuple): RGB color tuple
            lifetime (float): Lifetime in seconds
            size (int): Particle size in pixels
        """
        self.position = position.copy()
        self.velocity = velocity.copy()
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = size
        self.active = True
    
    def update(self, dt):
        """Update particle position and lifetime."""
        if not self.active:
            return
        
        # Update position
        self.position = self.position + self.velocity * dt
        
        # Update lifetime
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.active = False
            return
        
        # Apply gravity/drag effects
        self.velocity = self.velocity * 0.98  # Slight drag
    
    def render(self, screen):
        """Render the particle."""
        if not self.active or not PYGAME_AVAILABLE:
            return
        
        # Calculate alpha based on remaining lifetime
        alpha_ratio = self.lifetime / self.max_lifetime
        alpha = int(255 * alpha_ratio)
        
        # Fade color
        faded_color = (
            int(self.color[0] * alpha_ratio),
            int(self.color[1] * alpha_ratio),
            int(self.color[2] * alpha_ratio)
        )
        
        # Draw particle
        pygame.draw.circle(screen, faded_color, 
                         (int(self.position.x), int(self.position.y)), 
                         max(1, int(self.size * alpha_ratio)))
    
    def is_active(self):
        """Check if particle is still active."""
        return self.active


class ExplosionEffect:
    """Explosion effect with multiple particles."""
    
    def __init__(self, position, size=AsteroidSize.MEDIUM, intensity=1.0):
        """
        Initialize explosion effect.
        
        Args:
            position (Vector2): Explosion center
            size (AsteroidSize): Size determines particle count and spread
            intensity (float): Effect intensity multiplier
        """
        self.position = position.copy()
        self.particles = []
        self.active = True
        self.creation_time = time.time()
        
        # Determine particle count based on size
        particle_counts = {
            AsteroidSize.SMALL: 8,
            AsteroidSize.MEDIUM: 15,
            AsteroidSize.LARGE: 25
        }
        particle_count = int(particle_counts.get(size, 15) * intensity)
        
        # Create particles
        for _ in range(particle_count):
            # Random direction and speed
            angle = random.uniform(0, 360)
            speed = random.uniform(50, 150) * intensity
            velocity = Vector2.from_angle(angle, speed)
            
            # Random color (orange/red/yellow explosion colors)
            colors = [
                (255, 100, 0),   # Orange
                (255, 50, 0),    # Red-orange
                (255, 200, 0),   # Yellow-orange
                (255, 0, 0),     # Red
                (255, 255, 0)    # Yellow
            ]
            color = random.choice(colors)
            
            # Random lifetime and size
            lifetime = random.uniform(0.5, 1.5)
            particle_size = random.randint(2, 4)
            
            particle = Particle(position, velocity, color, lifetime, particle_size)
            self.particles.append(particle)
    
    def update(self, dt):
        """Update all particles in the explosion."""
        if not self.active:
            return
        
        # Update all particles
        for particle in self.particles:
            particle.update(dt)
        
        # Remove inactive particles
        self.particles = [p for p in self.particles if p.is_active()]
        
        # Deactivate explosion when all particles are gone
        if not self.particles:
            self.active = False
    
    def render(self, screen):
        """Render all particles in the explosion."""
        if not self.active:
            return
        
        for particle in self.particles:
            particle.render(screen)
    
    def is_active(self):
        """Check if explosion is still active."""
        return self.active


class ThrustEffect:
    """Enhanced thrust effect for spaceship."""
    
    def __init__(self):
        """Initialize thrust effect."""
        self.particles = []
        self.active = False
    
    def update(self, dt, spaceship_position, spaceship_rotation, is_thrusting, spaceship_radius=12):
        """
        Update thrust effect.
        
        Args:
            dt (float): Delta time
            spaceship_position (Vector2): Spaceship position
            spaceship_rotation (float): Spaceship rotation in degrees
            is_thrusting (bool): Whether spaceship is thrusting
            spaceship_radius (float): Spaceship radius for proper positioning
        """
        self.active = is_thrusting
        
        if is_thrusting:
            # Create new thrust particles
            if len(self.particles) < 15:  # Limit particle count
                # Calculate thrust origin (behind spaceship, scaled to ship size)
                thrust_offset = Vector2.from_angle(spaceship_rotation + 180, spaceship_radius)
                thrust_position = spaceship_position + thrust_offset
                
                # Add some randomness to position
                random_offset = Vector2(
                    random.uniform(-3, 3),
                    random.uniform(-3, 3)
                )
                thrust_position = thrust_position + random_offset
                
                # Thrust direction with spread
                thrust_angle = spaceship_rotation + 180 + random.uniform(-20, 20)
                thrust_speed = random.uniform(80, 120)
                thrust_velocity = Vector2.from_angle(thrust_angle, thrust_speed)
                
                # Thrust colors (blue/white flame)
                colors = [
                    (0, 100, 255),    # Blue
                    (100, 150, 255),  # Light blue
                    (255, 255, 255),  # White
                    (200, 200, 255)   # Very light blue
                ]
                color = random.choice(colors)
                
                lifetime = random.uniform(0.1, 0.3)
                size = random.randint(1, 3)
                
                particle = Particle(thrust_position, thrust_velocity, color, lifetime, size)
                self.particles.append(particle)
        
        # Update existing particles
        for particle in self.particles:
            particle.update(dt)
        
        # Remove inactive particles
        self.particles = [p for p in self.particles if p.is_active()]
    
    def render(self, screen):
        """Render thrust particles."""
        for particle in self.particles:
            particle.render(screen)


class StarField:
    """Background starfield effect."""
    
    def __init__(self, star_count=300):  # More stars for larger screen
        """
        Initialize starfield.
        
        Args:
            star_count (int): Number of stars
        """
        self.stars = []
        
        for _ in range(star_count):
            star = {
                'position': Vector2(
                    random.uniform(0, SCREEN_WIDTH),
                    random.uniform(0, SCREEN_HEIGHT)
                ),
                'brightness': random.uniform(0.3, 1.0),
                'size': random.randint(1, 2),
                'twinkle_speed': random.uniform(0.5, 2.0),
                'twinkle_offset': random.uniform(0, math.pi * 2)
            }
            self.stars.append(star)
    
    def update(self, dt):
        """Update star twinkling."""
        current_time = time.time()
        
        for star in self.stars:
            # Calculate twinkling brightness
            twinkle = math.sin(current_time * star['twinkle_speed'] + star['twinkle_offset'])
            star['current_brightness'] = star['brightness'] * (0.7 + 0.3 * twinkle)
    
    def render(self, screen):
        """Render starfield."""
        if not PYGAME_AVAILABLE:
            return
        
        for star in self.stars:
            brightness = int(255 * star.get('current_brightness', star['brightness']))
            color = (brightness, brightness, brightness)
            
            pygame.draw.circle(screen, color,
                             (int(star['position'].x), int(star['position'].y)),
                             star['size'])


class EffectsManager:
    """Manager for all visual effects."""
    
    def __init__(self):
        """Initialize effects manager."""
        self.explosions = []
        self.thrust_effect = ThrustEffect()
        self.starfield = StarField()
        self.screen_shake_timer = 0.0
        self.screen_shake_intensity = 0.0
    
    def add_explosion(self, position, size=AsteroidSize.MEDIUM, intensity=1.0):
        """
        Add an explosion effect.
        
        Args:
            position (Vector2): Explosion position
            size (AsteroidSize): Explosion size
            intensity (float): Effect intensity
        """
        explosion = ExplosionEffect(position, size, intensity)
        self.explosions.append(explosion)
        
        # Add screen shake for larger explosions
        if size == AsteroidSize.LARGE:
            self.add_screen_shake(0.3, 5.0)
        elif size == AsteroidSize.MEDIUM:
            self.add_screen_shake(0.2, 3.0)
        else:
            self.add_screen_shake(0.1, 2.0)
    
    def add_screen_shake(self, duration, intensity):
        """
        Add screen shake effect.
        
        Args:
            duration (float): Shake duration in seconds
            intensity (float): Shake intensity
        """
        self.screen_shake_timer = max(self.screen_shake_timer, duration)
        self.screen_shake_intensity = max(self.screen_shake_intensity, intensity)
    
    def update(self, dt, spaceship=None):
        """
        Update all effects.
        
        Args:
            dt (float): Delta time
            spaceship: Spaceship object for thrust effects
        """
        # Update explosions
        for explosion in self.explosions:
            explosion.update(dt)
        
        # Remove inactive explosions
        self.explosions = [e for e in self.explosions if e.is_active()]
        
        # Update thrust effect
        if spaceship and spaceship.is_active():
            self.thrust_effect.update(dt, spaceship.position, spaceship.rotation, spaceship.is_thrusting, spaceship.radius)
        
        # Update starfield
        self.starfield.update(dt)
        
        # Update screen shake
        if self.screen_shake_timer > 0:
            self.screen_shake_timer -= dt
            if self.screen_shake_timer <= 0:
                self.screen_shake_intensity = 0.0
    
    def get_screen_shake_offset(self):
        """
        Get current screen shake offset.
        
        Returns:
            Vector2: Screen shake offset
        """
        if self.screen_shake_timer <= 0:
            return Vector2(0, 0)
        
        # Calculate shake based on remaining time and intensity
        shake_factor = (self.screen_shake_timer / 0.3) * self.screen_shake_intensity
        
        return Vector2(
            random.uniform(-shake_factor, shake_factor),
            random.uniform(-shake_factor, shake_factor)
        )
    
    def render_background(self, screen):
        """Render background effects."""
        self.starfield.render(screen)
    
    def render_effects(self, screen):
        """Render all foreground effects."""
        # Render explosions
        for explosion in self.explosions:
            explosion.render(screen)
        
        # Render thrust effect
        self.thrust_effect.render(screen)
    
    def clear_all(self):
        """Clear all effects."""
        self.explosions.clear()
        self.thrust_effect.particles.clear()
        self.screen_shake_timer = 0.0
        self.screen_shake_intensity = 0.0
    
    def get_active_effect_count(self):
        """
        Get count of active effects.
        
        Returns:
            dict: Count of different effect types
        """
        return {
            'explosions': len(self.explosions),
            'thrust_particles': len(self.thrust_effect.particles),
            'total_particles': sum(len(e.particles) for e in self.explosions) + len(self.thrust_effect.particles)
        }