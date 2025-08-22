"""
Integration tests for the complete Asteroids game.
Tests the interaction between all game systems.
"""

import unittest
import time
from unittest.mock import Mock, patch
from game_manager import GameManager, GameState
from objects.asteroid import AsteroidSize
from objects.spaceship import Spaceship
from objects.projectile import ProjectileManager
from utils.vector2 import Vector2
from utils.collision import CollisionDetector


class TestGameIntegration(unittest.TestCase):
    """Integration tests for complete game functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.game_manager = GameManager()
    
    def test_complete_game_flow(self):
        """Test a complete game flow from start to game over."""
        # Start new game
        self.game_manager.start_new_game()
        
        # Verify initial state
        self.assertEqual(self.game_manager.state, GameState.PLAYING)
        self.assertEqual(self.game_manager.lives, 3)
        self.assertEqual(self.game_manager.score, 0)
        self.assertGreater(self.game_manager.asteroid_field.get_count(), 0)
        
        # Simulate losing all lives
        for _ in range(3):
            self.game_manager._handle_spaceship_collision()
        
        # Should be game over
        self.assertEqual(self.game_manager.state, GameState.GAME_OVER)
        self.assertEqual(self.game_manager.lives, 0)
        self.assertFalse(self.game_manager.spaceship.is_active())
    
    def test_wave_progression(self):
        """Test wave progression and difficulty increase."""
        self.game_manager.start_new_game()
        
        initial_wave = self.game_manager.wave_number
        initial_asteroid_count = self.game_manager.asteroid_field.get_count()
        
        # Clear all asteroids to trigger wave completion
        self.game_manager.asteroid_field.clear_all()
        
        # Update to trigger wave transition
        self.game_manager._update_playing(0.01, {})
        
        # Should be in wave transition
        self.assertEqual(self.game_manager.state, GameState.WAVE_TRANSITION)
        
        # Complete wave transition
        while self.game_manager.state == GameState.WAVE_TRANSITION:
            self.game_manager._update_wave_transition(0.1)
        
        # Should advance to next wave
        self.assertEqual(self.game_manager.wave_number, initial_wave + 1)
        self.assertEqual(self.game_manager.state, GameState.PLAYING)
        self.assertGreater(self.game_manager.asteroid_field.get_count(), 0)
    
    def test_projectile_asteroid_collision_chain(self):
        """Test projectile hitting asteroid and creating fragments."""
        self.game_manager.start_new_game()
        
        # Create a large asteroid at known position
        large_asteroid = self.game_manager.asteroid_field.spawn_asteroid_at_position(
            Vector2(200, 200), AsteroidSize.LARGE, Vector2(0, 0)
        )
        
        # Create a projectile aimed at the asteroid
        projectile_pos = Vector2(150, 200)
        projectile_vel = Vector2(10, 0)  # Moving right toward asteroid
        
        # Add projectile to manager
        from objects.projectile import Projectile
        projectile = Projectile(projectile_pos, projectile_vel)
        self.game_manager.projectile_manager.add_projectile(projectile)
        
        initial_score = self.game_manager.score
        initial_asteroid_count = self.game_manager.asteroid_field.get_count()
        
        # Update until collision occurs
        for _ in range(10):  # Limit iterations to prevent infinite loop
            self.game_manager._update_playing(0.1, {})
            
            # Check if collision occurred (projectile destroyed, score increased)
            if not projectile.is_active() and self.game_manager.score > initial_score:
                break
        
        # Verify collision effects
        self.assertGreater(self.game_manager.score, initial_score)
        self.assertFalse(projectile.is_active())
        self.assertFalse(large_asteroid.is_active())
        
        # Should have created medium asteroid fragments
        medium_asteroids = self.game_manager.asteroid_field.get_asteroids_by_size(AsteroidSize.MEDIUM)
        self.assertGreater(len(medium_asteroids), 0)
    
    def test_spaceship_controls_integration(self):
        """Test spaceship controls integration with game manager."""
        self.game_manager.start_new_game()
        
        # Test movement controls
        keys = {'up': True, 'right': True}
        original_pos = self.game_manager.spaceship.position.copy()
        original_rotation = self.game_manager.spaceship.rotation
        
        # Update with input
        self.game_manager._update_playing(0.1, keys)
        
        # Spaceship should have moved and rotated
        self.assertNotEqual(self.game_manager.spaceship.position, original_pos)
        self.assertNotEqual(self.game_manager.spaceship.rotation, original_rotation)
    
    def test_firing_system_integration(self):
        """Test projectile firing system integration."""
        self.game_manager.start_new_game()
        
        # Reset spaceship firing cooldown
        self.game_manager.spaceship.last_fire_time = 0
        
        keys = {'space': True}
        initial_projectile_count = self.game_manager.projectile_manager.get_count()
        initial_shots_fired = self.game_manager.shots_fired
        
        # Update with firing input
        self.game_manager._update_playing(0.01, keys)
        
        # Should have fired a projectile
        self.assertEqual(self.game_manager.projectile_manager.get_count(), initial_projectile_count + 1)
        self.assertEqual(self.game_manager.shots_fired, initial_shots_fired + 1)
    
    def test_collision_system_integration(self):
        """Test collision detection system integration."""
        # Test collision detection utilities
        test_results = self.game_manager.test_collision_system()
        
        # Verify collision detection is working
        self.assertIn('spaceship_collision', test_results)
        self.assertIn('projectile_collision', test_results)
        self.assertIsInstance(test_results['spaceship_distance'], float)
        self.assertIsInstance(test_results['projectile_distance'], float)
    
    def test_pause_resume_functionality(self):
        """Test pause and resume functionality."""
        self.game_manager.start_new_game()
        
        # Pause game
        self.game_manager.pause_game()
        self.assertEqual(self.game_manager.state, GameState.PAUSED)
        
        # Resume game
        self.game_manager.unpause_game()
        self.assertEqual(self.game_manager.state, GameState.PLAYING)
        
        # Test toggle
        self.game_manager.toggle_pause()
        self.assertEqual(self.game_manager.state, GameState.PAUSED)
        
        self.game_manager.toggle_pause()
        self.assertEqual(self.game_manager.state, GameState.PLAYING)
    
    def test_scoring_system_integration(self):
        """Test scoring system with different asteroid sizes."""
        self.game_manager.start_new_game()
        
        # Test scoring for different asteroid sizes
        from config import LARGE_ASTEROID_POINTS, MEDIUM_ASTEROID_POINTS, SMALL_ASTEROID_POINTS
        
        initial_score = self.game_manager.score
        
        # Simulate destroying asteroids of different sizes
        large_asteroid = self.game_manager.asteroid_field.spawn_asteroid_at_position(
            Vector2(100, 100), AsteroidSize.LARGE
        )
        medium_asteroid = self.game_manager.asteroid_field.spawn_asteroid_at_position(
            Vector2(200, 100), AsteroidSize.MEDIUM
        )
        small_asteroid = self.game_manager.asteroid_field.spawn_asteroid_at_position(
            Vector2(300, 100), AsteroidSize.SMALL
        )
        
        # Manually award points (simulating destruction)
        self.game_manager.score += large_asteroid.points_value
        self.game_manager.score += medium_asteroid.points_value
        self.game_manager.score += small_asteroid.points_value
        
        expected_score = initial_score + LARGE_ASTEROID_POINTS + MEDIUM_ASTEROID_POINTS + SMALL_ASTEROID_POINTS
        self.assertEqual(self.game_manager.score, expected_score)
    
    def test_invulnerability_system(self):
        """Test invulnerability system after respawn."""
        self.game_manager.start_new_game()
        
        # Trigger collision to activate invulnerability
        self.game_manager._handle_spaceship_collision()
        
        # Should be invulnerable
        self.assertGreater(self.game_manager.invulnerability_timer, 0)
        
        # Update to decrease invulnerability timer
        original_timer = self.game_manager.invulnerability_timer
        self.game_manager._update_playing(0.1, {})
        
        # Timer should have decreased
        self.assertLess(self.game_manager.invulnerability_timer, original_timer)
    
    def test_accuracy_calculation(self):
        """Test accuracy calculation system."""
        self.game_manager.start_new_game()
        
        # Set up known values
        self.game_manager.shots_fired = 10
        self.game_manager.asteroids_destroyed = 7
        
        # Update to trigger accuracy calculation
        self.game_manager._update_playing(0.01, {})
        
        expected_accuracy = (7 / 10) * 100  # 70%
        self.assertEqual(self.game_manager.accuracy, expected_accuracy)
    
    def test_high_score_system(self):
        """Test high score tracking."""
        self.game_manager.start_new_game()
        
        # Set a score higher than current high score
        self.game_manager.score = 5000
        self.game_manager.high_score = 3000
        
        # Trigger game over
        self.game_manager._game_over()
        
        # High score should be updated
        self.assertEqual(self.game_manager.high_score, 5000)
    
    def test_game_state_transitions(self):
        """Test all game state transitions."""
        # Start in menu
        self.assertEqual(self.game_manager.state, GameState.MENU)
        
        # Start game
        self.game_manager.start_new_game()
        self.assertEqual(self.game_manager.state, GameState.PLAYING)
        
        # Pause
        self.game_manager.pause_game()
        self.assertEqual(self.game_manager.state, GameState.PAUSED)
        
        # Resume
        self.game_manager.unpause_game()
        self.assertEqual(self.game_manager.state, GameState.PLAYING)
        
        # Wave transition
        self.game_manager._start_wave_transition()
        self.assertEqual(self.game_manager.state, GameState.WAVE_TRANSITION)
        
        # Complete transition
        self.game_manager._advance_to_next_wave()
        self.assertEqual(self.game_manager.state, GameState.PLAYING)
        
        # Game over
        self.game_manager._game_over()
        self.assertEqual(self.game_manager.state, GameState.GAME_OVER)
        
        # Reset to menu
        self.game_manager.reset_to_menu()
        self.assertEqual(self.game_manager.state, GameState.MENU)
    
    def test_object_lifecycle_management(self):
        """Test proper lifecycle management of game objects."""
        self.game_manager.start_new_game()
        
        # All objects should be active initially
        self.assertTrue(self.game_manager.spaceship.is_active())
        self.assertGreater(self.game_manager.asteroid_field.get_count(), 0)
        
        # Reset to menu should deactivate objects
        self.game_manager.reset_to_menu()
        
        self.assertFalse(self.game_manager.spaceship.is_active())
        self.assertEqual(self.game_manager.asteroid_field.get_count(), 0)
        self.assertEqual(self.game_manager.projectile_manager.get_count(), 0)
    
    def test_edge_case_handling(self):
        """Test edge case handling."""
        # Test with no asteroids
        self.game_manager.start_new_game()
        self.game_manager.asteroid_field.clear_all()
        
        # Should trigger wave transition
        self.game_manager._update_playing(0.01, {})
        self.assertEqual(self.game_manager.state, GameState.WAVE_TRANSITION)
        
        # Test with maximum projectiles
        for _ in range(20):  # Try to exceed limit
            self.game_manager.projectile_manager.fire_from_spaceship(self.game_manager.spaceship)
            self.game_manager.spaceship.last_fire_time = 0  # Reset cooldown
        
        # Should not exceed maximum
        self.assertLessEqual(self.game_manager.projectile_manager.get_count(), 
                           self.game_manager.projectile_manager.max_projectiles)


class TestGamePerformance(unittest.TestCase):
    """Performance tests for the game."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.game_manager = GameManager()
        self.game_manager.start_new_game()
    
    def test_update_performance(self):
        """Test that game updates perform within reasonable time."""
        # Fill game with objects
        for _ in range(10):
            self.game_manager.asteroid_field.spawn_asteroid_at_position(
                Vector2(100 + _ * 50, 100), AsteroidSize.LARGE
            )
        
        for _ in range(10):
            self.game_manager.projectile_manager.fire_from_spaceship(self.game_manager.spaceship)
            self.game_manager.spaceship.last_fire_time = 0
        
        # Time multiple updates
        start_time = time.time()
        for _ in range(100):
            self.game_manager.update(1/60, {})  # 60 FPS
        end_time = time.time()
        
        # Should complete 100 updates in reasonable time (less than 1 second)
        total_time = end_time - start_time
        self.assertLess(total_time, 1.0, f"100 updates took {total_time:.3f} seconds")
    
    def test_collision_detection_performance(self):
        """Test collision detection performance with many objects."""
        # Create many asteroids
        for i in range(20):
            self.game_manager.asteroid_field.spawn_asteroid_at_position(
                Vector2(50 + i * 30, 100), AsteroidSize.SMALL
            )
        
        # Create many projectiles
        for i in range(10):
            from objects.projectile import Projectile
            projectile = Projectile(Vector2(25, 100 + i * 10), Vector2(5, 0))
            self.game_manager.projectile_manager.add_projectile(projectile)
        
        # Time collision detection
        start_time = time.time()
        for _ in range(50):
            self.game_manager._handle_collisions()
        end_time = time.time()
        
        # Should complete collision detection quickly
        total_time = end_time - start_time
        self.assertLess(total_time, 0.5, f"50 collision checks took {total_time:.3f} seconds")


if __name__ == '__main__':
    unittest.main()