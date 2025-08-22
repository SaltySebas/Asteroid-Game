import time
from objects.game_object import GameObject, PYGAME_AVAILABLE
from utils.vector2 import Vector2
from config import (
    SPACESHIP_SIZE, SPACESHIP_THRUST_POWER, SPACESHIP_ROTATION_SPEED,
    FRICTION, MAX_VELOCITY, WHITE, RED, FIRING_COOLDOWN
)

if PYGAME_AVAILABLE:
    import pygame


class Spaceship(GameObject):
    """Player-controlled spaceship with thrust, rotation, and firing capabilities."""
    
    def __init__(self, position=None):
        """
        Initialize the spaceship.
        
        Args:
            position (Vector2): Starting position (defaults to center of screen)
        """
        super().__init__(position, Vector2.zero(), 0.0, SPACESHIP_SIZE)
        
        # Spaceship-specific properties
        self.thrust_power = SPACESHIP_THRUST_POWER
        self.rotation_speed = SPACESHIP_ROTATION_SPEED
        self.is_thrusting = False
        self.max_velocity = MAX_VELOCITY
        
        # Input state
        self.input_thrust = False
        self.input_rotate_left = False
        self.input_rotate_right = False
        self.input_fire = False
        
        # Firing system
        self.last_fire_time = 0
        self.firing_cooldown = FIRING_COOLDOWN
        
        # Visual effects
        self.thrust_particles = []
    
    def handle_input(self, keys_pressed):
        """
        Handle keyboard input for spaceship controls.
        
        Args:
            keys_pressed: Dictionary-like object with key states (e.g., pygame.key.get_pressed())
        """
        if PYGAME_AVAILABLE:
            # Use pygame key constants - support both arrow keys and WASD
            self.input_thrust = (keys_pressed.get(pygame.K_UP, False) or 
                               keys_pressed.get(pygame.K_w, False))
            self.input_rotate_left = (keys_pressed.get(pygame.K_LEFT, False) or 
                                    keys_pressed.get(pygame.K_a, False))
            self.input_rotate_right = (keys_pressed.get(pygame.K_RIGHT, False) or 
                                     keys_pressed.get(pygame.K_d, False))
            self.input_fire = (keys_pressed.get(pygame.K_SPACE, False) or 
                             keys_pressed.get(pygame.K_LCTRL, False) or
                             keys_pressed.get(pygame.K_RCTRL, False))
        else:
            # For testing without pygame, accept direct key names
            self.input_thrust = keys_pressed.get('up', False)
            self.input_rotate_left = keys_pressed.get('left', False)
            self.input_rotate_right = keys_pressed.get('right', False)
            self.input_fire = keys_pressed.get('space', False)
    
    def update(self, dt):
        """
        Update the spaceship's state including movement and input handling.
        
        Args:
            dt (float): Delta time in seconds since last update
        """
        if not self.active:
            return
        
        # Handle rotation
        if self.input_rotate_left:
            self.rotation -= self.rotation_speed * dt * 60  # Scale by 60 for frame-rate independence
        if self.input_rotate_right:
            self.rotation += self.rotation_speed * dt * 60
        
        # Normalize rotation to 0-360 degrees
        self.rotation = self.rotation % 360
        
        # Handle thrust
        self.is_thrusting = self.input_thrust
        if self.is_thrusting:
            self.apply_thrust(dt)
        
        # Apply friction
        self.velocity = self.velocity * (FRICTION ** (dt * 60))
        
        # Limit maximum velocity
        if self.velocity.magnitude() > self.max_velocity:
            self.velocity = self.velocity.normalize() * self.max_velocity
        
        # Update position (parent class handles screen wrapping)
        super().update(dt)
        
        # Update thrust particles
        self._update_thrust_particles(dt)
    
    def apply_thrust(self, dt):
        """
        Apply thrust in the forward direction.
        
        Args:
            dt (float): Delta time in seconds
        """
        thrust_vector = self.get_forward_vector() * self.thrust_power * dt * 60
        self.velocity = self.velocity + thrust_vector
        
        # Create thrust particle effect
        if PYGAME_AVAILABLE:
            self._create_thrust_particle()
    
    def fire_projectile(self):
        """
        Attempt to fire a projectile.
        
        Returns:
            dict or None: Projectile data if fired, None if on cooldown
        """
        current_time = time.time()
        
        # Check firing cooldown
        if current_time - self.last_fire_time < self.firing_cooldown:
            return None
        
        self.last_fire_time = current_time
        
        # Calculate projectile spawn position (slightly in front of spaceship)
        spawn_offset = self.get_forward_vector() * (self.radius + 2)
        spawn_position = self.position + spawn_offset
        
        # Calculate projectile velocity (spaceship velocity + forward thrust)
        projectile_velocity = self.velocity + self.get_forward_vector() * 60.0  # 500% faster: 12.0 * 5.0 = 60.0
        
        return {
            'position': spawn_position,
            'velocity': projectile_velocity,
            'rotation': self.rotation
        }
    
    def can_fire(self):
        """
        Check if the spaceship can fire (not on cooldown).
        
        Returns:
            bool: True if can fire, False if on cooldown
        """
        current_time = time.time()
        return current_time - self.last_fire_time >= self.firing_cooldown
    
    def render(self, screen):
        """
        Render the spaceship to the screen.
        
        Args:
            screen (pygame.Surface): The screen surface to render to
        """
        if not self.active or not PYGAME_AVAILABLE or not hasattr(pygame, 'draw'):
            return
        
        # Calculate spaceship triangle points
        points = self._get_spaceship_points()
        
        # Draw spaceship triangle
        pygame.draw.polygon(screen, WHITE, points, 2)
        
        # Draw thrust effect if thrusting
        if self.is_thrusting:
            self._render_thrust_effect(screen)
        
        # Render thrust particles
        self._render_thrust_particles(screen)
    
    def _get_spaceship_points(self):
        """
        Calculate the triangle points for rendering the spaceship.
        
        Returns:
            list: List of (x, y) tuples representing triangle vertices
        """
        # Create triangle pointing in the forward direction
        forward = self.get_forward_vector()
        right = forward.rotate(90)  # Perpendicular vector
        
        # Triangle vertices relative to center
        nose = forward * self.radius
        left_wing = (forward * -self.radius * 0.5) + (right * self.radius * 0.7)
        right_wing = (forward * -self.radius * 0.5) + (right * -self.radius * 0.7)
        
        # Convert to screen coordinates
        points = [
            (int(self.position.x + nose.x), int(self.position.y + nose.y)),
            (int(self.position.x + left_wing.x), int(self.position.y + left_wing.y)),
            (int(self.position.x + right_wing.x), int(self.position.y + right_wing.y))
        ]
        
        return points
    
    def _render_thrust_effect(self, screen):
        """
        Render the thrust flame effect.
        
        Args:
            screen (pygame.Surface): The screen surface to render to
        """
        if not PYGAME_AVAILABLE:
            return
        
        # Calculate thrust flame points
        forward = self.get_forward_vector()
        right = forward.rotate(90)
        
        # Flame extends backward from the ship
        flame_length = self.radius * 1.5
        flame_base = forward * -self.radius * 0.5
        flame_tip = forward * -(self.radius * 0.5 + flame_length)
        
        flame_points = [
            (int(self.position.x + flame_base.x + right.x * self.radius * 0.3), 
             int(self.position.y + flame_base.y + right.y * self.radius * 0.3)),
            (int(self.position.x + flame_tip.x), int(self.position.y + flame_tip.y)),
            (int(self.position.x + flame_base.x - right.x * self.radius * 0.3), 
             int(self.position.y + flame_base.y - right.y * self.radius * 0.3))
        ]
        
        pygame.draw.polygon(screen, RED, flame_points)
    
    def _create_thrust_particle(self):
        """Create a thrust particle for visual effect."""
        if len(self.thrust_particles) < 10:  # Limit particle count
            # Create particle behind the ship
            backward = self.get_forward_vector() * -1
            particle_pos = self.position + backward * self.radius
            particle_vel = backward * 2 + Vector2.from_angle(self.rotation + ((-1 + 2 * time.time()) % 1) * 60 - 30, 1)
            
            self.thrust_particles.append({
                'position': particle_pos,
                'velocity': particle_vel,
                'lifetime': 0.3,  # seconds
                'max_lifetime': 0.3
            })
    
    def _update_thrust_particles(self, dt):
        """Update thrust particle positions and lifetimes."""
        for particle in self.thrust_particles[:]:  # Copy list to avoid modification during iteration
            particle['position'] = particle['position'] + particle['velocity'] * dt
            particle['lifetime'] -= dt
            
            if particle['lifetime'] <= 0:
                self.thrust_particles.remove(particle)
    
    def _render_thrust_particles(self, screen):
        """Render thrust particles."""
        if not PYGAME_AVAILABLE:
            return
        
        for particle in self.thrust_particles:
            alpha = particle['lifetime'] / particle['max_lifetime']
            color = (int(255 * alpha), int(100 * alpha), 0)  # Orange fading to transparent
            
            pygame.draw.circle(screen, color, 
                             (int(particle['position'].x), int(particle['position'].y)), 
                             2)
    
    def reset_position(self, position=None):
        """
        Reset spaceship to starting state.
        
        Args:
            position (Vector2): New position (defaults to center of screen)
        """
        if position:
            self.position = position.copy()
        else:
            from config import SCREEN_WIDTH, SCREEN_HEIGHT
            self.position = Vector2(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        
        self.velocity = Vector2.zero()
        self.rotation = 0.0
        self.is_thrusting = False
        self.thrust_particles.clear()
        self.active = True