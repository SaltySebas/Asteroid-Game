from enum import Enum
from objects.spaceship import Spaceship
from objects.asteroid import AsteroidField, AsteroidSize
from objects.projectile import ProjectileManager
from utils.collision import CollisionDetector
from utils.vector2 import Vector2
from config import (
    STARTING_LIVES, STARTING_ASTEROIDS, MAX_PROJECTILES, MAX_ASTEROIDS,
    LARGE_ASTEROID_POINTS, MEDIUM_ASTEROID_POINTS, SMALL_ASTEROID_POINTS,
    SCREEN_WIDTH, SCREEN_HEIGHT
)


class GameState(Enum):
    """Enumeration for game states."""
    MENU = "menu"
    PLAYING = "playing"
    GAME_OVER = "game_over"
    PAUSED = "paused"
    WAVE_TRANSITION = "wave_transition"


class GameManager:
    """Central game manager handling state, scoring, lives, and wave progression."""
    
    def __init__(self):
        """Initialize the game manager."""
        # Game state
        self.state = GameState.MENU
        self.score = 0
        self.lives = STARTING_LIVES
        self.wave_number = 1
        self.high_score = 0
        
        # Game objects
        self.spaceship = Spaceship()
        self.asteroid_field = AsteroidField(max_asteroids=MAX_ASTEROIDS)
        self.projectile_manager = ProjectileManager(max_projectiles=MAX_PROJECTILES)
        
        # Game timing
        self.wave_transition_timer = 0.0
        self.wave_transition_duration = 2.0  # seconds
        self.invulnerability_timer = 0.0
        self.invulnerability_duration = 2.0  # seconds after respawn
        
        # Statistics
        self.asteroids_destroyed = 0
        self.shots_fired = 0
        self.accuracy = 0.0
    
    def start_new_game(self):
        """Start a new game, resetting all state."""
        self.state = GameState.PLAYING
        self.score = 0
        self.lives = STARTING_LIVES
        self.wave_number = 1
        self.asteroids_destroyed = 0
        self.shots_fired = 0
        self.accuracy = 0.0
        
        # Reset game objects
        self.spaceship.reset_position()
        self.asteroid_field.wave_number = 1
        self.asteroid_field.spawn_wave(STARTING_ASTEROIDS)
        self.projectile_manager.clear_all()
        
        # Reset timers
        self.wave_transition_timer = 0.0
        self.invulnerability_timer = self.invulnerability_duration
    
    def update(self, dt, keys_pressed):
        """
        Update the game state.
        
        Args:
            dt (float): Delta time in seconds
            keys_pressed: Dictionary-like object with key states
        """
        if self.state == GameState.PLAYING:
            self._update_playing(dt, keys_pressed)
        elif self.state == GameState.WAVE_TRANSITION:
            self._update_wave_transition(dt)
        elif self.state == GameState.GAME_OVER:
            self._update_game_over(keys_pressed)
        elif self.state == GameState.MENU:
            self._update_menu(keys_pressed)
        elif self.state == GameState.PAUSED:
            self._update_paused(keys_pressed)
    
    def _update_playing(self, dt, keys_pressed):
        """Update game during playing state."""
        # Update invulnerability timer
        if self.invulnerability_timer > 0:
            self.invulnerability_timer -= dt
        
        # Handle spaceship input and update
        # Set input flags directly from our key mapping
        self.spaceship.input_thrust = keys_pressed.get('up', False)
        self.spaceship.input_rotate_left = keys_pressed.get('left', False)
        self.spaceship.input_rotate_right = keys_pressed.get('right', False)
        self.spaceship.input_fire = keys_pressed.get('space', False)
        
        # Handle firing
        if self.spaceship.input_fire and self.projectile_manager.can_fire():
            if self.projectile_manager.fire_from_spaceship(self.spaceship):
                self.shots_fired += 1
        
        # Update game objects
        self.spaceship.update(dt)
        self.projectile_manager.update(dt)
        self.asteroid_field.update(dt)
        
        # Handle collisions
        self._handle_collisions()
        
        # Check wave completion
        if self.asteroid_field.is_wave_complete():
            self._start_wave_transition()
        
        # Update accuracy
        if self.shots_fired > 0:
            self.accuracy = (self.asteroids_destroyed / self.shots_fired) * 100
    
    def _update_wave_transition(self, dt):
        """Update during wave transition."""
        self.wave_transition_timer += dt
        
        if self.wave_transition_timer >= self.wave_transition_duration:
            self._advance_to_next_wave()
    
    def _update_game_over(self, keys_pressed):
        """Update during game over state."""
        # Check for restart input (spacebar or enter)
        restart_keys = ['space', 'return']
        if any(keys_pressed.get(key, False) for key in restart_keys):
            self.start_new_game()
    
    def _update_menu(self, keys_pressed):
        """Update during menu state."""
        # Check for start game input
        start_keys = ['space', 'return']
        if any(keys_pressed.get(key, False) for key in start_keys):
            self.start_new_game()
    
    def _update_paused(self, keys_pressed):
        """Update during paused state."""
        # Check for unpause input (P key or escape)
        unpause_keys = ['p', 'escape']
        if any(keys_pressed.get(key, False) for key in unpause_keys):
            self.state = GameState.PLAYING
    
    def _handle_collisions(self):
        """Handle all collision detection and responses."""
        active_asteroids = self.asteroid_field.get_active_asteroids()
        active_projectiles = self.projectile_manager.get_active_projectiles()
        
        # Projectile-asteroid collisions
        projectiles_to_remove = []
        asteroids_hit = []
        
        for projectile in active_projectiles:
            if not projectile.is_active():
                continue
            
            colliding_asteroids = CollisionDetector.get_collision_objects(active_asteroids, projectile)
            
            for asteroid in colliding_asteroids:
                if asteroid.is_active() and asteroid not in asteroids_hit:
                    # Award points based on asteroid size
                    points_awarded = asteroid.points_value
                    self.score += points_awarded
                    self.asteroids_destroyed += 1
                    
                    # Create visual feedback data for explosion effects
                    explosion_data = {
                        'position': asteroid.position.copy(),
                        'size': asteroid.size,
                        'velocity': asteroid.velocity.copy()
                    }
                    
                    # Break asteroid and add fragments
                    fragments = self.asteroid_field.break_asteroid(asteroid)
                    
                    # Track asteroid as hit to prevent double-hits
                    asteroids_hit.append(asteroid)
                    
                    # Mark projectile for removal
                    if projectile not in projectiles_to_remove:
                        projectiles_to_remove.append(projectile)
                    
                    # Store explosion data for visual effects (task 10)
                    if not hasattr(self, 'explosion_effects'):
                        self.explosion_effects = []
                    self.explosion_effects.append(explosion_data)
                    
                    break  # Projectile can only hit one asteroid
        
        # Remove hit projectiles
        for projectile in projectiles_to_remove:
            projectile.destroy()
        
        # Spaceship-asteroid collisions (only if not invulnerable)
        if self.invulnerability_timer <= 0 and self.spaceship.is_active():
            colliding_asteroids = CollisionDetector.get_collision_objects(active_asteroids, self.spaceship)
            
            if colliding_asteroids:
                # Find the closest colliding asteroid for better collision response
                closest_asteroid = CollisionDetector.find_closest_object(colliding_asteroids, self.spaceship)
                if closest_asteroid:
                    collision_data = {
                        'spaceship_position': self.spaceship.position.copy(),
                        'asteroid_position': closest_asteroid.position.copy(),
                        'asteroid_size': closest_asteroid.size
                    }
                    
                    # Store collision data for visual effects
                    if not hasattr(self, 'collision_effects'):
                        self.collision_effects = []
                    self.collision_effects.append(collision_data)
                
                self._handle_spaceship_collision()
        
        # Asteroid-asteroid collisions (optional physics enhancement)
        self._handle_asteroid_collisions(active_asteroids)
    
    def _handle_spaceship_collision(self):
        """Handle spaceship collision with asteroid."""
        self.lives -= 1
        
        if self.lives <= 0:
            self._game_over()
        else:
            # Respawn spaceship with invulnerability
            self.spaceship.reset_position()
            self.invulnerability_timer = self.invulnerability_duration
    
    def _start_wave_transition(self):
        """Start transition to next wave."""
        self.state = GameState.WAVE_TRANSITION
        self.wave_transition_timer = 0.0
        
        # Bonus points for completing wave
        wave_bonus = self.wave_number * 100
        self.score += wave_bonus
    
    def _advance_to_next_wave(self):
        """Advance to the next wave."""
        self.wave_number += 1
        self.asteroid_field.advance_wave()
        self.state = GameState.PLAYING
        
        # Reset spaceship position and give brief invulnerability
        self.spaceship.reset_position()
        self.invulnerability_timer = 1.0  # Brief invulnerability for new wave
    
    def _game_over(self):
        """Handle game over."""
        self.state = GameState.GAME_OVER
        
        # Update high score
        if self.score > self.high_score:
            self.high_score = self.score
        
        # Deactivate spaceship
        self.spaceship.destroy()
    
    def pause_game(self):
        """Pause the game if currently playing."""
        if self.state == GameState.PLAYING:
            self.state = GameState.PAUSED
    
    def unpause_game(self):
        """Unpause the game if currently paused."""
        if self.state == GameState.PAUSED:
            self.state = GameState.PLAYING
    
    def toggle_pause(self):
        """Toggle pause state."""
        if self.state == GameState.PLAYING:
            self.pause_game()
        elif self.state == GameState.PAUSED:
            self.unpause_game()
    
    def get_game_info(self):
        """
        Get current game information for display.
        
        Returns:
            dict: Dictionary containing game state information
        """
        return {
            'state': self.state,
            'score': self.score,
            'high_score': self.high_score,
            'lives': self.lives,
            'wave': self.wave_number,
            'asteroids_remaining': self.asteroid_field.get_count(),
            'accuracy': round(self.accuracy, 1),
            'asteroids_destroyed': self.asteroids_destroyed,
            'shots_fired': self.shots_fired,
            'is_invulnerable': self.invulnerability_timer > 0
        }
    
    def get_wave_progress(self):
        """
        Get wave transition progress (0.0 to 1.0).
        
        Returns:
            float: Progress through wave transition
        """
        if self.state != GameState.WAVE_TRANSITION:
            return 0.0
        
        return min(1.0, self.wave_transition_timer / self.wave_transition_duration)
    
    def add_bonus_points(self, points):
        """
        Add bonus points to the score.
        
        Args:
            points (int): Points to add
        """
        self.score += points
    
    def get_asteroids_by_size(self, size):
        """
        Get asteroids of a specific size.
        
        Args:
            size (AsteroidSize): Size to filter by
            
        Returns:
            list: List of asteroids of the specified size
        """
        return self.asteroid_field.get_asteroids_by_size(size)
    
    def get_remaining_points_value(self):
        """
        Get total point value of remaining asteroids.
        
        Returns:
            int: Total points that could still be earned
        """
        return self.asteroid_field.get_total_points_value()
    
    def is_playing(self):
        """Check if game is in playing state."""
        return self.state == GameState.PLAYING
    
    def is_game_over(self):
        """Check if game is over."""
        return self.state == GameState.GAME_OVER
    
    def is_paused(self):
        """Check if game is paused."""
        return self.state == GameState.PAUSED
    
    def is_in_menu(self):
        """Check if game is in menu."""
        return self.state == GameState.MENU
    
    def is_wave_transitioning(self):
        """Check if game is transitioning between waves."""
        return self.state == GameState.WAVE_TRANSITION
    
    def render_all(self, screen):
        """
        Render all game objects.
        
        Args:
            screen (pygame.Surface): The screen surface to render to
        """
        # Render asteroids
        self.asteroid_field.render(screen)
        
        # Render projectiles
        self.projectile_manager.render(screen)
        
        # Render spaceship (with invulnerability flashing)
        if self.spaceship.is_active():
            if self.invulnerability_timer <= 0 or int(self.invulnerability_timer * 10) % 2:
                self.spaceship.render(screen)
    
    def reset_to_menu(self):
        """Reset game to menu state."""
        self.state = GameState.MENU
        self.spaceship.destroy()
        self.asteroid_field.clear_all()
        self.projectile_manager.clear_all()
    
    def _handle_asteroid_collisions(self, active_asteroids):
        """Handle asteroid-asteroid collisions for more realistic physics."""
        # Get all collision pairs
        collision_pairs = CollisionDetector.get_all_collisions(active_asteroids)
        
        for asteroid1, asteroid2 in collision_pairs:
            if asteroid1.is_active() and asteroid2.is_active():
                # Simple elastic collision response
                # Calculate collision normal
                collision_vector = asteroid2.position - asteroid1.position
                distance = collision_vector.magnitude()
                
                if distance > 0:
                    collision_normal = collision_vector.normalize()
                    
                    # Separate asteroids to prevent overlap
                    overlap = (asteroid1.radius + asteroid2.radius) - distance
                    if overlap > 0:
                        separation = collision_normal * (overlap * 0.5)
                        asteroid1.position = asteroid1.position - separation
                        asteroid2.position = asteroid2.position + separation
                    
                    # Exchange velocity components along collision normal
                    relative_velocity = asteroid1.velocity - asteroid2.velocity
                    velocity_along_normal = relative_velocity.dot(collision_normal)
                    
                    # Don't resolve if velocities are separating
                    if velocity_along_normal > 0:
                        continue
                    
                    # Apply collision response (simplified)
                    restitution = 0.8  # Bounce factor
                    impulse = collision_normal * velocity_along_normal * restitution
                    
                    asteroid1.velocity = asteroid1.velocity - impulse
                    asteroid2.velocity = asteroid2.velocity + impulse
    
    def get_collision_effects(self):
        """
        Get and clear collision effects for visual rendering.
        
        Returns:
            dict: Dictionary containing explosion and collision effect data
        """
        effects = {
            'explosions': getattr(self, 'explosion_effects', []),
            'collisions': getattr(self, 'collision_effects', [])
        }
        
        # Clear effects after retrieving them
        self.explosion_effects = []
        self.collision_effects = []
        
        return effects
    
    def test_collision_system(self):
        """
        Test the collision system with sample objects.
        
        Returns:
            dict: Test results
        """
        # Create test objects
        from objects.spaceship import Spaceship
        from objects.asteroid import Asteroid, AsteroidSize
        from objects.projectile import Projectile
        from utils.vector2 import Vector2
        
        test_spaceship = Spaceship(Vector2(100, 100))
        test_asteroid = Asteroid(Vector2(110, 100), Vector2(0, 0), AsteroidSize.LARGE)
        test_projectile = Projectile(Vector2(105, 100), Vector2(5, 0))
        
        # Test spaceship-asteroid collision
        spaceship_collision = CollisionDetector.check_circle_collision(test_spaceship, test_asteroid)
        
        # Test projectile-asteroid collision
        projectile_collision = CollisionDetector.check_circle_collision(test_projectile, test_asteroid)
        
        # Test collision distances
        spaceship_distance = test_spaceship.distance_to(test_asteroid)
        projectile_distance = test_projectile.distance_to(test_asteroid)
        
        return {
            'spaceship_collision': spaceship_collision,
            'projectile_collision': projectile_collision,
            'spaceship_distance': spaceship_distance,
            'projectile_distance': projectile_distance,
            'spaceship_radius': test_spaceship.radius,
            'asteroid_radius': test_asteroid.radius,
            'projectile_radius': test_projectile.radius
        }
    
    def __repr__(self):
        return f"GameManager(state={self.state.value}, score={self.score}, lives={self.lives}, wave={self.wave_number})"