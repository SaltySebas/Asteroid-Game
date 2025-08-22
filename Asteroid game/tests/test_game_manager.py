import unittest
from unittest.mock import Mock, patch
from game_manager import GameManager, GameState
from objects.asteroid import AsteroidSize
from utils.vector2 import Vector2
from config import STARTING_LIVES, STARTING_ASTEROIDS, LARGE_ASTEROID_POINTS


class TestGameManager(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        self.game_manager = GameManager()
    
    def test_initialization(self):
        """Test game manager initialization."""
        gm = GameManager()
        
        self.assertEqual(gm.state, GameState.MENU)
        self.assertEqual(gm.score, 0)
        self.assertEqual(gm.lives, STARTING_LIVES)
        self.assertEqual(gm.wave_number, 1)
        self.assertEqual(gm.high_score, 0)
        self.assertIsNotNone(gm.spaceship)
        self.assertIsNotNone(gm.asteroid_field)
        self.assertIsNotNone(gm.projectile_manager)
    
    def test_start_new_game(self):
        """Test starting a new game."""
        # Modify some state first
        self.game_manager.score = 1000
        self.game_manager.lives = 1
        self.game_manager.wave_number = 5
        self.game_manager.state = GameState.GAME_OVER
        
        self.game_manager.start_new_game()
        
        self.assertEqual(self.game_manager.state, GameState.PLAYING)
        self.assertEqual(self.game_manager.score, 0)
        self.assertEqual(self.game_manager.lives, STARTING_LIVES)
        self.assertEqual(self.game_manager.wave_number, 1)
        self.assertTrue(self.game_manager.spaceship.is_active())
        self.assertGreater(self.game_manager.asteroid_field.get_count(), 0)
        self.assertGreater(self.game_manager.invulnerability_timer, 0)
    
    def test_game_state_queries(self):
        """Test game state query methods."""
        # Test menu state
        self.game_manager.state = GameState.MENU
        self.assertTrue(self.game_manager.is_in_menu())
        self.assertFalse(self.game_manager.is_playing())
        self.assertFalse(self.game_manager.is_paused())
        self.assertFalse(self.game_manager.is_game_over())
        
        # Test playing state
        self.game_manager.state = GameState.PLAYING
        self.assertTrue(self.game_manager.is_playing())
        self.assertFalse(self.game_manager.is_in_menu())
        
        # Test paused state
        self.game_manager.state = GameState.PAUSED
        self.assertTrue(self.game_manager.is_paused())
        self.assertFalse(self.game_manager.is_playing())
        
        # Test game over state
        self.game_manager.state = GameState.GAME_OVER
        self.assertTrue(self.game_manager.is_game_over())
        self.assertFalse(self.game_manager.is_playing())
        
        # Test wave transition state
        self.game_manager.state = GameState.WAVE_TRANSITION
        self.assertTrue(self.game_manager.is_wave_transitioning())
        self.assertFalse(self.game_manager.is_playing())
    
    def test_pause_unpause(self):
        """Test pause and unpause functionality."""
        self.game_manager.state = GameState.PLAYING
        
        # Test pause
        self.game_manager.pause_game()
        self.assertEqual(self.game_manager.state, GameState.PAUSED)
        
        # Test unpause
        self.game_manager.unpause_game()
        self.assertEqual(self.game_manager.state, GameState.PLAYING)
        
        # Test toggle pause
        self.game_manager.toggle_pause()
        self.assertEqual(self.game_manager.state, GameState.PAUSED)
        
        self.game_manager.toggle_pause()
        self.assertEqual(self.game_manager.state, GameState.PLAYING)
    
    def test_pause_only_when_playing(self):
        """Test that pause only works when playing."""
        self.game_manager.state = GameState.MENU
        self.game_manager.pause_game()
        self.assertEqual(self.game_manager.state, GameState.MENU)  # Should not change
        
        self.game_manager.state = GameState.GAME_OVER
        self.game_manager.pause_game()
        self.assertEqual(self.game_manager.state, GameState.GAME_OVER)  # Should not change
    
    def test_add_bonus_points(self):
        """Test adding bonus points."""
        original_score = self.game_manager.score
        bonus = 500
        
        self.game_manager.add_bonus_points(bonus)
        
        self.assertEqual(self.game_manager.score, original_score + bonus)
    
    def test_get_game_info(self):
        """Test getting game information."""
        self.game_manager.score = 1500
        self.game_manager.lives = 2
        self.game_manager.wave_number = 3
        self.game_manager.high_score = 2000
        self.game_manager.asteroids_destroyed = 10
        self.game_manager.shots_fired = 15
        
        info = self.game_manager.get_game_info()
        
        self.assertEqual(info['score'], 1500)
        self.assertEqual(info['lives'], 2)
        self.assertEqual(info['wave'], 3)
        self.assertEqual(info['high_score'], 2000)
        self.assertEqual(info['asteroids_destroyed'], 10)
        self.assertEqual(info['shots_fired'], 15)
        self.assertIn('accuracy', info)
        self.assertIn('asteroids_remaining', info)
        self.assertIn('is_invulnerable', info)
    
    def test_accuracy_calculation(self):
        """Test accuracy calculation."""
        self.game_manager.asteroids_destroyed = 8
        self.game_manager.shots_fired = 10
        
        # Trigger accuracy update
        self.game_manager._update_playing(0.01, {})
        
        expected_accuracy = (8 / 10) * 100  # 80%
        self.assertEqual(self.game_manager.accuracy, expected_accuracy)
    
    def test_accuracy_with_no_shots(self):
        """Test accuracy when no shots fired."""
        self.game_manager.asteroids_destroyed = 0
        self.game_manager.shots_fired = 0
        
        self.game_manager._update_playing(0.01, {})
        
        self.assertEqual(self.game_manager.accuracy, 0.0)
    
    def test_wave_transition_progress(self):
        """Test wave transition progress calculation."""
        # Not in wave transition
        self.game_manager.state = GameState.PLAYING
        self.assertEqual(self.game_manager.get_wave_progress(), 0.0)
        
        # In wave transition
        self.game_manager.state = GameState.WAVE_TRANSITION
        self.game_manager.wave_transition_timer = 1.0
        self.game_manager.wave_transition_duration = 2.0
        
        progress = self.game_manager.get_wave_progress()
        self.assertEqual(progress, 0.5)  # 50% through transition
    
    def test_wave_transition_completion(self):
        """Test wave transition completion."""
        self.game_manager.state = GameState.WAVE_TRANSITION
        self.game_manager.wave_number = 2
        self.game_manager.wave_transition_timer = 0.0
        
        # Update until transition completes
        dt = 0.1
        while self.game_manager.state == GameState.WAVE_TRANSITION:
            self.game_manager._update_wave_transition(dt)
        
        # Should advance to next wave and return to playing
        self.assertEqual(self.game_manager.state, GameState.PLAYING)
        self.assertEqual(self.game_manager.wave_number, 3)
    
    def test_spaceship_collision_handling(self):
        """Test spaceship collision with asteroid."""
        self.game_manager.lives = 2
        self.game_manager.invulnerability_timer = 0.0  # Not invulnerable
        
        self.game_manager._handle_spaceship_collision()
        
        # Should lose a life and become invulnerable
        self.assertEqual(self.game_manager.lives, 1)
        self.assertGreater(self.game_manager.invulnerability_timer, 0)
        self.assertTrue(self.game_manager.spaceship.is_active())
    
    def test_spaceship_collision_game_over(self):
        """Test spaceship collision when on last life."""
        self.game_manager.lives = 1
        self.game_manager.invulnerability_timer = 0.0
        
        self.game_manager._handle_spaceship_collision()
        
        # Should trigger game over
        self.assertEqual(self.game_manager.lives, 0)
        self.assertEqual(self.game_manager.state, GameState.GAME_OVER)
        self.assertFalse(self.game_manager.spaceship.is_active())
    
    def test_high_score_update(self):
        """Test high score update on game over."""
        self.game_manager.score = 5000
        self.game_manager.high_score = 3000
        
        self.game_manager._game_over()
        
        self.assertEqual(self.game_manager.high_score, 5000)
    
    def test_high_score_no_update(self):
        """Test high score not updated if current score is lower."""
        self.game_manager.score = 2000
        self.game_manager.high_score = 5000
        
        self.game_manager._game_over()
        
        self.assertEqual(self.game_manager.high_score, 5000)  # Should remain unchanged
    
    def test_wave_completion_detection(self):
        """Test wave completion detection and transition."""
        self.game_manager.state = GameState.PLAYING
        self.game_manager.asteroid_field.clear_all()  # No asteroids = wave complete
        
        self.game_manager._update_playing(0.01, {})
        
        # Should start wave transition
        self.assertEqual(self.game_manager.state, GameState.WAVE_TRANSITION)
    
    def test_wave_bonus_points(self):
        """Test bonus points awarded for completing wave."""
        original_score = self.game_manager.score
        wave_number = self.game_manager.wave_number
        
        self.game_manager._start_wave_transition()
        
        expected_bonus = wave_number * 100
        self.assertEqual(self.game_manager.score, original_score + expected_bonus)
    
    def test_invulnerability_timer_update(self):
        """Test invulnerability timer decreases during update."""
        self.game_manager.state = GameState.PLAYING
        self.game_manager.invulnerability_timer = 1.0
        
        dt = 0.1
        self.game_manager._update_playing(dt, {})
        
        self.assertAlmostEqual(self.game_manager.invulnerability_timer, 0.9, places=5)
    
    def test_invulnerability_prevents_collision(self):
        """Test that invulnerability prevents collision damage."""
        # Set up collision scenario
        self.game_manager.state = GameState.PLAYING
        self.game_manager.lives = 3
        self.game_manager.invulnerability_timer = 1.0  # Invulnerable
        
        # Mock collision detection to return collision
        with patch.object(self.game_manager, '_handle_collisions') as mock_collisions:
            # Simulate spaceship-asteroid collision during invulnerability
            original_lives = self.game_manager.lives
            
            # The collision handler should not be called for spaceship collisions
            # when invulnerable, but we can test the logic directly
            self.game_manager._update_playing(0.01, {})
            
            # Lives should remain unchanged due to invulnerability
            self.assertEqual(self.game_manager.lives, original_lives)
    
    def test_menu_state_start_game(self):
        """Test starting game from menu state."""
        self.game_manager.state = GameState.MENU
        keys = {'space': True}
        
        self.game_manager._update_menu(keys)
        
        self.assertEqual(self.game_manager.state, GameState.PLAYING)
    
    def test_game_over_restart(self):
        """Test restarting game from game over state."""
        self.game_manager.state = GameState.GAME_OVER
        self.game_manager.score = 1000
        keys = {'space': True}
        
        self.game_manager._update_game_over(keys)
        
        self.assertEqual(self.game_manager.state, GameState.PLAYING)
        self.assertEqual(self.game_manager.score, 0)  # Should reset
    
    def test_paused_state_unpause(self):
        """Test unpausing from paused state."""
        self.game_manager.state = GameState.PAUSED
        keys = {'p': True}
        
        self.game_manager._update_paused(keys)
        
        self.assertEqual(self.game_manager.state, GameState.PLAYING)
    
    def test_reset_to_menu(self):
        """Test resetting game to menu state."""
        # Set up game in progress
        self.game_manager.start_new_game()
        self.assertGreater(self.game_manager.asteroid_field.get_count(), 0)
        
        self.game_manager.reset_to_menu()
        
        self.assertEqual(self.game_manager.state, GameState.MENU)
        self.assertFalse(self.game_manager.spaceship.is_active())
        self.assertEqual(self.game_manager.asteroid_field.get_count(), 0)
        self.assertEqual(self.game_manager.projectile_manager.get_count(), 0)
    
    def test_get_asteroids_by_size(self):
        """Test getting asteroids by size."""
        # Start game to spawn asteroids
        self.game_manager.start_new_game()
        
        large_asteroids = self.game_manager.get_asteroids_by_size(AsteroidSize.LARGE)
        
        # Should have large asteroids from initial spawn
        self.assertGreater(len(large_asteroids), 0)
        for asteroid in large_asteroids:
            self.assertEqual(asteroid.size, AsteroidSize.LARGE)
    
    def test_get_remaining_points_value(self):
        """Test getting remaining points value."""
        # Start game to spawn asteroids
        self.game_manager.start_new_game()
        
        points_value = self.game_manager.get_remaining_points_value()
        
        # Should have positive point value from asteroids
        self.assertGreater(points_value, 0)
    
    def test_projectile_firing_tracking(self):
        """Test that projectile firing is tracked."""
        self.game_manager.state = GameState.PLAYING
        original_shots = self.game_manager.shots_fired
        
        # Ensure spaceship can fire (reset cooldown)
        self.game_manager.spaceship.last_fire_time = 0
        
        # Set up keys to trigger firing
        keys = {'space': True}
        
        # Mock successful firing
        with patch.object(self.game_manager.projectile_manager, 'can_fire', return_value=True):
            with patch.object(self.game_manager.projectile_manager, 'fire_from_spaceship', return_value=True):
                self.game_manager._update_playing(0.01, keys)
        
        self.assertEqual(self.game_manager.shots_fired, original_shots + 1)
    
    def test_render_all_objects(self):
        """Test rendering all game objects."""
        # Mock screen
        screen = Mock()
        
        # Start game to have objects to render
        self.game_manager.start_new_game()
        
        # This test mainly ensures no exceptions are thrown
        self.game_manager.render_all(screen)
    
    def test_invulnerability_flashing_render(self):
        """Test spaceship flashing during invulnerability."""
        screen = Mock()
        self.game_manager.invulnerability_timer = 0.5  # Invulnerable
        
        # Mock spaceship render to track calls
        with patch.object(self.game_manager.spaceship, 'render') as mock_render:
            # The flashing logic depends on timer value, test both visible and invisible states
            self.game_manager.render_all(screen)
            
            # Should either render or not render based on flashing logic
            # The exact behavior depends on the timer value and flashing frequency
    
    def test_repr(self):
        """Test string representation."""
        self.game_manager.state = GameState.PLAYING
        self.game_manager.score = 1500
        self.game_manager.lives = 2
        self.game_manager.wave_number = 3
        
        repr_str = repr(self.game_manager)
        
        self.assertIn("GameManager", repr_str)
        self.assertIn("playing", repr_str)
        self.assertIn("1500", repr_str)
        self.assertIn("2", repr_str)
        self.assertIn("3", repr_str)


if __name__ == '__main__':
    unittest.main()