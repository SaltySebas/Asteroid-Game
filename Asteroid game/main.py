#!/usr/bin/env python3
"""
Python Asteroids Game - Main Entry Point

A classic 2D space shooter game built with pygame where players control a spaceship
to destroy asteroids that break into smaller fragments.
"""

import sys
import pygame
from game_manager import GameManager, GameState
from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, BLACK, WHITE


class AsteroidsGame:
    """Main game class handling pygame initialization and the game loop."""
    
    def __init__(self):
        """Initialize the game."""
        # Initialize pygame
        pygame.init()
        pygame.mixer.init()
        
        # Set up display
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Python Asteroids")
        
        # Set up clock for frame rate control
        self.clock = pygame.time.Clock()
        
        # Initialize game manager
        self.game_manager = GameManager()
        
        # Initialize effects system
        from effects import EffectsManager
        self.effects_manager = EffectsManager()
        
        # Font for UI text
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 24)
        
        # Game running flag
        self.running = True
    
    def run(self):
        """Main game loop."""
        while self.running:
            # Calculate delta time
            dt = self.clock.tick(FPS) / 1000.0  # Convert to seconds
            
            # Handle events
            self.handle_events()
            
            # Get current key states
            keys_pressed = self.get_key_states()
            
            # Update game
            self.game_manager.update(dt, keys_pressed)
            
            # Update effects
            self.effects_manager.update(dt, self.game_manager.spaceship)
            
            # Handle collision effects
            self._process_collision_effects()
            
            # Render everything
            self.render()
            
            # Update display
            pygame.display.flip()
        
        # Clean up
        pygame.quit()
        sys.exit()
    
    def handle_events(self):
        """Handle pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                # Handle single key press events
                if event.key == pygame.K_ESCAPE:
                    if self.game_manager.is_playing():
                        self.game_manager.toggle_pause()
                    else:
                        self.running = False
                
                elif event.key == pygame.K_p:
                    if self.game_manager.is_playing() or self.game_manager.is_paused():
                        self.game_manager.toggle_pause()
                
                elif event.key == pygame.K_r:
                    # Reset to menu
                    self.game_manager.reset_to_menu()
                    self.effects_manager.clear_all()
    
    def get_key_states(self):
        """
        Get current keyboard state in a format compatible with game manager.
        
        Returns:
            dict: Dictionary mapping key names to boolean states
        """
        keys = pygame.key.get_pressed()
        
        return {
            # Support both arrow keys and WASD
            'up': keys[pygame.K_UP] or keys[pygame.K_w],
            'left': keys[pygame.K_LEFT] or keys[pygame.K_a],
            'right': keys[pygame.K_RIGHT] or keys[pygame.K_d],
            'down': keys[pygame.K_DOWN] or keys[pygame.K_s],
            # Multiple shooting options
            'space': keys[pygame.K_SPACE] or keys[pygame.K_LCTRL] or keys[pygame.K_RCTRL],
            'return': keys[pygame.K_RETURN],
            'p': keys[pygame.K_p],
            'escape': keys[pygame.K_ESCAPE],
            'r': keys[pygame.K_r]
        }
    
    def _process_collision_effects(self):
        """Process collision effects from game manager."""
        if hasattr(self.game_manager, 'get_collision_effects'):
            effects = self.game_manager.get_collision_effects()
            
            # Add explosion effects
            for explosion_data in effects['explosions']:
                self.effects_manager.add_explosion(
                    explosion_data['position'],
                    explosion_data['size'],
                    1.0
                )
            
            # Add collision effects (could add sparks, etc.)
            for collision_data in effects['collisions']:
                # Add small explosion at collision point
                self.effects_manager.add_explosion(
                    collision_data['spaceship_position'],
                    collision_data['asteroid_size'],
                    0.5
                )
    
    def render(self):
        """Render the entire game."""
        # Get screen shake offset
        shake_offset = self.effects_manager.get_screen_shake_offset()
        
        # Clear screen
        self.screen.fill(BLACK)
        
        # Render background effects (starfield)
        self.effects_manager.render_background(self.screen)
        
        # Apply screen shake by translating the screen
        if shake_offset.magnitude() > 0:
            # Create a temporary surface for shake effect
            temp_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            temp_surface.fill(BLACK)
            self.effects_manager.render_background(temp_surface)
            
            # Render game content to temp surface
            self._render_game_content(temp_surface)
            
            # Blit with shake offset
            self.screen.blit(temp_surface, (int(shake_offset.x), int(shake_offset.y)))
        else:
            # Render normally
            self._render_game_content(self.screen)
    
    def _render_game_content(self, surface):
        """Render game content to the specified surface."""
        # Render based on game state
        if self.game_manager.is_in_menu():
            self.render_menu(surface)
        elif self.game_manager.is_playing():
            self.render_game(surface)
        elif self.game_manager.is_paused():
            self.render_game(surface)
            self.render_pause_overlay(surface)
        elif self.game_manager.is_wave_transitioning():
            self.render_game(surface)
            self.render_wave_transition(surface)
        elif self.game_manager.is_game_over():
            self.render_game_over(surface)
    
    def render_menu(self, surface=None):
        """Render the main menu."""
        if surface is None:
            surface = self.screen
            
        # Title
        title_text = self.font_large.render("ASTEROIDS", True, WHITE)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        surface.blit(title_text, title_rect)
        
        # Instructions
        instructions = [
            "SPACE or ENTER - Start Game",
            "",
            "Controls:",
            "W/↑ - Thrust",
            "A/← D/→ - Rotate",
            "SPACE/CTRL - Fire",
            "P - Pause",
            "ESC - Quit",
            "",
            f"High Score: {self.game_manager.high_score}"
        ]
        
        y_offset = SCREEN_HEIGHT // 2
        for instruction in instructions:
            if instruction:  # Skip empty lines
                text = self.font_small.render(instruction, True, WHITE)
                text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
                surface.blit(text, text_rect)
            y_offset += 25
    
    def render_game(self, surface=None):
        """Render the main game."""
        if surface is None:
            surface = self.screen
            
        # Render all game objects
        self.game_manager.render_all(surface)
        
        # Render visual effects
        self.effects_manager.render_effects(surface)
        
        # Render UI
        self.render_ui(surface)
    
    def render_ui(self, surface=None):
        """Render game UI elements."""
        if surface is None:
            surface = self.screen
            
        game_info = self.game_manager.get_game_info()
        
        # Score
        score_text = self.font_medium.render(f"Score: {game_info['score']}", True, WHITE)
        surface.blit(score_text, (10, 10))
        
        # Lives
        lives_text = self.font_medium.render(f"Lives: {game_info['lives']}", True, WHITE)
        surface.blit(lives_text, (10, 45))
        
        # Wave
        wave_text = self.font_medium.render(f"Wave: {game_info['wave']}", True, WHITE)
        surface.blit(wave_text, (10, 80))
        
        # Asteroids remaining
        asteroids_text = self.font_small.render(f"Asteroids: {game_info['asteroids_remaining']}", True, WHITE)
        surface.blit(asteroids_text, (SCREEN_WIDTH - 200, 10))
        
        # Accuracy
        accuracy_text = self.font_small.render(f"Accuracy: {game_info['accuracy']:.1f}%", True, WHITE)
        surface.blit(accuracy_text, (SCREEN_WIDTH - 200, 35))
        
        # High score
        high_score_text = self.font_small.render(f"High: {game_info['high_score']}", True, WHITE)
        surface.blit(high_score_text, (SCREEN_WIDTH - 200, 60))
        
        # Invulnerability indicator
        if game_info['is_invulnerable']:
            invuln_text = self.font_small.render("INVULNERABLE", True, (255, 255, 0))
            invuln_rect = invuln_text.get_rect(center=(SCREEN_WIDTH // 2, 30))
            surface.blit(invuln_text, invuln_rect)
        
        # Effects debug info (optional)
        if hasattr(self, 'effects_manager'):
            effect_counts = self.effects_manager.get_active_effect_count()
            debug_text = self.font_small.render(f"Effects: {effect_counts['total_particles']}", True, (100, 100, 100))
            surface.blit(debug_text, (10, SCREEN_HEIGHT - 25))
    
    def render_pause_overlay(self, surface=None):
        """Render pause overlay."""
        if surface is None:
            surface = self.screen
            
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        surface.blit(overlay, (0, 0))
        
        # Pause text
        pause_text = self.font_large.render("PAUSED", True, WHITE)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        surface.blit(pause_text, pause_rect)
        
        # Instructions
        instruction_text = self.font_medium.render("Press P or ESC to resume", True, WHITE)
        instruction_rect = instruction_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        surface.blit(instruction_text, instruction_rect)
    
    def render_wave_transition(self, surface=None):
        """Render wave transition overlay."""
        if surface is None:
            surface = self.screen
            
        game_info = self.game_manager.get_game_info()
        progress = self.game_manager.get_wave_progress()
        
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(64)
        overlay.fill(BLACK)
        surface.blit(overlay, (0, 0))
        
        # Wave complete text
        wave_text = self.font_large.render(f"WAVE {game_info['wave'] - 1} COMPLETE", True, WHITE)
        wave_rect = wave_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        surface.blit(wave_text, wave_rect)
        
        # Bonus points
        bonus = (game_info['wave'] - 1) * 100
        bonus_text = self.font_medium.render(f"Bonus: {bonus} points", True, (0, 255, 0))
        bonus_rect = bonus_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        surface.blit(bonus_text, bonus_rect)
        
        # Next wave text
        next_text = self.font_medium.render(f"Preparing Wave {game_info['wave']}...", True, WHITE)
        next_rect = next_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        surface.blit(next_text, next_rect)
        
        # Progress bar
        bar_width = 300
        bar_height = 10
        bar_x = (SCREEN_WIDTH - bar_width) // 2
        bar_y = SCREEN_HEIGHT // 2 + 100
        
        # Background bar
        pygame.draw.rect(surface, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)
        
        # Progress fill
        fill_width = int(bar_width * progress)
        if fill_width > 0:
            pygame.draw.rect(surface, (0, 255, 0), (bar_x + 2, bar_y + 2, fill_width - 4, bar_height - 4))
    
    def render_game_over(self, surface=None):
        """Render game over screen."""
        if surface is None:
            surface = self.screen
            
        game_info = self.game_manager.get_game_info()
        
        # Game over text
        game_over_text = self.font_large.render("GAME OVER", True, WHITE)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
        surface.blit(game_over_text, game_over_rect)
        
        # Final score
        score_text = self.font_medium.render(f"Final Score: {game_info['score']}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        surface.blit(score_text, score_rect)
        
        # High score
        if game_info['score'] == game_info['high_score'] and game_info['score'] > 0:
            new_high_text = self.font_medium.render("NEW HIGH SCORE!", True, (255, 255, 0))
            new_high_rect = new_high_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 10))
            surface.blit(new_high_text, new_high_rect)
        else:
            high_text = self.font_medium.render(f"High Score: {game_info['high_score']}", True, WHITE)
            high_rect = high_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 10))
            surface.blit(high_text, high_rect)
        
        # Statistics
        stats = [
            f"Wave Reached: {game_info['wave']}",
            f"Asteroids Destroyed: {game_info['asteroids_destroyed']}",
            f"Accuracy: {game_info['accuracy']:.1f}%"
        ]
        
        y_offset = SCREEN_HEIGHT // 2 + 30
        for stat in stats:
            stat_text = self.font_small.render(stat, True, WHITE)
            stat_rect = stat_text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            surface.blit(stat_text, stat_rect)
            y_offset += 25
        
        # Restart instructions
        restart_text = self.font_medium.render("SPACE or ENTER - Play Again", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 120))
        surface.blit(restart_text, restart_rect)
        
        menu_text = self.font_small.render("R - Return to Menu", True, WHITE)
        menu_rect = menu_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 150))
        surface.blit(menu_text, menu_rect)


def main():
    """Main entry point."""
    print("Python Asteroids Game")
    print("====================")
    print("Controls:")
    print("  W/↑ - Thrust")
    print("  A/← - Rotate Left")
    print("  D/→ - Rotate Right")
    print("  SPACE/CTRL - Fire")
    print("  P - Pause")
    print("  ESC - Quit/Menu")
    print("  R - Reset to Menu")
    print()
    
    try:
        # Check pygame availability
        try:
            import pygame
            print(f"Pygame version: {pygame.version.ver}")
        except ImportError:
            print("ERROR: Pygame is not installed!")
            print("Please install pygame: pip install pygame")
            sys.exit(1)
        
        # Initialize and run game
        game = AsteroidsGame()
        print("Starting game...")
        game.run()
        
    except KeyboardInterrupt:
        print("\nGame interrupted by user")
        pygame.quit()
        sys.exit()
    except pygame.error as e:
        print(f"Pygame error: {e}")
        print("Make sure your system supports the required display mode")
        pygame.quit()
        sys.exit(1)
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        import traceback
        traceback.print_exc()
        pygame.quit()
        sys.exit(1)
    finally:
        print("Thanks for playing Python Asteroids!")


if __name__ == "__main__":
    main()