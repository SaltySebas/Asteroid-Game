import unittest
import time
from unittest.mock import Mock, patch
from objects.spaceship import Spaceship, PYGAME_AVAILABLE
from utils.vector2 import Vector2
from config import SCREEN_WIDTH, SCREEN_HEIGHT, SPACESHIP_THRUST_POWER, SPACESHIP_ROTATION_SPEED

if PYGAME_AVAILABLE:
    import pygame


class TestSpaceship(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        self.spaceship = Spaceship()
        if PYGAME_AVAILABLE:
            pygame.init()
            self.screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        else:
            self.screen = Mock()
    
    def tearDown(self):
        """Clean up after tests."""
        if PYGAME_AVAILABLE:
            pygame.quit()
    
    def test_initialization(self):
        """Test spaceship initialization."""
        ship = Spaceship()
        
        # Should be at center of screen
        expected_pos = Vector2(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.assertEqual(ship.position, expected_pos)
        self.assertEqual(ship.velocity, Vector2.zero())
        self.assertEqual(ship.rotation, 0.0)
        self.assertFalse(ship.is_thrusting)
        self.assertTrue(ship.active)
        
        # Input states should be false
        self.assertFalse(ship.input_thrust)
        self.assertFalse(ship.input_rotate_left)
        self.assertFalse(ship.input_rotate_right)
        self.assertFalse(ship.input_fire)
    
    def test_initialization_custom_position(self):
        """Test spaceship initialization with custom position."""
        pos = Vector2(100, 200)
        ship = Spaceship(pos)
        
        self.assertEqual(ship.position, pos)
    
    def test_handle_input_thrust(self):
        """Test thrust input handling."""
        keys = {'up': True}
        self.spaceship.handle_input(keys)
        
        self.assertTrue(self.spaceship.input_thrust)
    
    def test_handle_input_rotation(self):
        """Test rotation input handling."""
        # Test left rotation
        keys = {'left': True}
        self.spaceship.handle_input(keys)
        self.assertTrue(self.spaceship.input_rotate_left)
        
        # Test right rotation
        keys = {'right': True}
        self.spaceship.handle_input(keys)
        self.assertTrue(self.spaceship.input_rotate_right)
    
    def test_handle_input_fire(self):
        """Test fire input handling."""
        keys = {'space': True}
        self.spaceship.handle_input(keys)
        
        self.assertTrue(self.spaceship.input_fire)
    
    def test_rotation_update(self):
        """Test spaceship rotation during update."""
        dt = 1.0 / 60.0  # 60 FPS
        
        # Test left rotation (start from 10 degrees to avoid normalization issues)
        self.spaceship.rotation = 10.0
        self.spaceship.input_rotate_left = True
        original_rotation = self.spaceship.rotation
        self.spaceship.update(dt)
        
        expected_rotation = original_rotation - SPACESHIP_ROTATION_SPEED
        self.assertAlmostEqual(self.spaceship.rotation, expected_rotation, places=5)
        
        # Test right rotation
        self.spaceship.input_rotate_left = False
        self.spaceship.input_rotate_right = True
        original_rotation = self.spaceship.rotation
        self.spaceship.update(dt)
        
        expected_rotation = original_rotation + SPACESHIP_ROTATION_SPEED
        self.assertAlmostEqual(self.spaceship.rotation, expected_rotation, places=5)
    
    def test_rotation_normalization(self):
        """Test that rotation is normalized to 0-360 degrees."""
        self.spaceship.rotation = 370
        self.spaceship.update(1.0 / 60.0)
        
        self.assertAlmostEqual(self.spaceship.rotation, 10, places=5)
        
        self.spaceship.rotation = -10
        self.spaceship.update(1.0 / 60.0)
        
        self.assertAlmostEqual(self.spaceship.rotation, 350, places=5)
    
    def test_thrust_application(self):
        """Test thrust application."""
        dt = 1.0 / 60.0
        original_velocity = self.spaceship.velocity.copy()
        
        self.spaceship.input_thrust = True
        self.spaceship.update(dt)
        
        # Velocity should have increased in forward direction
        self.assertGreater(self.spaceship.velocity.magnitude(), original_velocity.magnitude())
        self.assertTrue(self.spaceship.is_thrusting)
    
    def test_thrust_direction(self):
        """Test that thrust is applied in the forward direction."""
        dt = 1.0 / 60.0
        
        # Set rotation to 90 degrees (pointing down in screen coordinates)
        self.spaceship.rotation = 90
        self.spaceship.input_thrust = True
        self.spaceship.update(dt)
        
        # Velocity should be primarily in the Y direction (positive Y is down)
        self.assertGreater(abs(self.spaceship.velocity.y), abs(self.spaceship.velocity.x))
        self.assertGreater(self.spaceship.velocity.y, 0)
    
    def test_friction_application(self):
        """Test that friction is applied to velocity."""
        # Give spaceship some initial velocity
        self.spaceship.velocity = Vector2(5, 0)
        original_magnitude = self.spaceship.velocity.magnitude()
        
        # Update without thrust
        self.spaceship.input_thrust = False
        self.spaceship.update(1.0 / 60.0)
        
        # Velocity should have decreased due to friction
        self.assertLess(self.spaceship.velocity.magnitude(), original_magnitude)
    
    def test_max_velocity_limit(self):
        """Test that velocity is limited to maximum."""
        # Apply thrust for many frames to exceed max velocity
        dt = 1.0 / 60.0
        self.spaceship.input_thrust = True
        
        for _ in range(100):  # Many updates
            self.spaceship.update(dt)
        
        # Velocity should not exceed maximum
        self.assertLessEqual(self.spaceship.velocity.magnitude(), self.spaceship.max_velocity + 0.1)
    
    def test_fire_projectile_success(self):
        """Test successful projectile firing."""
        projectile_data = self.spaceship.fire_projectile()
        
        self.assertIsNotNone(projectile_data)
        self.assertIn('position', projectile_data)
        self.assertIn('velocity', projectile_data)
        self.assertIn('rotation', projectile_data)
        
        # Position should be slightly in front of spaceship
        expected_distance = self.spaceship.radius + 2
        actual_distance = self.spaceship.position.distance_to(projectile_data['position'])
        self.assertAlmostEqual(actual_distance, expected_distance, places=1)
    
    def test_fire_projectile_cooldown(self):
        """Test projectile firing cooldown."""
        # Fire first projectile
        first_projectile = self.spaceship.fire_projectile()
        self.assertIsNotNone(first_projectile)
        
        # Immediately try to fire again - should fail due to cooldown
        second_projectile = self.spaceship.fire_projectile()
        self.assertIsNone(second_projectile)
        
        # Check can_fire method
        self.assertFalse(self.spaceship.can_fire())
    
    def test_fire_projectile_after_cooldown(self):
        """Test projectile firing after cooldown expires."""
        # Fire first projectile
        self.spaceship.fire_projectile()
        
        # Manually set last_fire_time to simulate cooldown expiration
        self.spaceship.last_fire_time = time.time() - self.spaceship.firing_cooldown - 0.1
        
        # Check that we can fire
        self.assertTrue(self.spaceship.can_fire())
        
        # Should be able to fire again
        second_projectile = self.spaceship.fire_projectile()
        self.assertIsNotNone(second_projectile)
    
    def test_projectile_velocity_inheritance(self):
        """Test that projectile inherits spaceship velocity."""
        # Give spaceship some velocity
        self.spaceship.velocity = Vector2(3, 2)
        
        projectile_data = self.spaceship.fire_projectile()
        
        # Projectile velocity should include spaceship velocity
        self.assertGreater(projectile_data['velocity'].magnitude(), 8.0)  # Should be > forward speed alone
    
    def test_get_spaceship_points(self):
        """Test spaceship triangle point calculation."""
        points = self.spaceship._get_spaceship_points()
        
        self.assertEqual(len(points), 3)  # Triangle has 3 points
        
        # All points should be tuples of integers
        for point in points:
            self.assertIsInstance(point, tuple)
            self.assertEqual(len(point), 2)
            self.assertIsInstance(point[0], int)
            self.assertIsInstance(point[1], int)
    
    def test_reset_position(self):
        """Test spaceship position reset."""
        # Modify spaceship state
        self.spaceship.position = Vector2(100, 100)
        self.spaceship.velocity = Vector2(5, 3)
        self.spaceship.rotation = 45
        self.spaceship.is_thrusting = True
        
        # Reset to default position
        self.spaceship.reset_position()
        
        expected_pos = Vector2(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.assertEqual(self.spaceship.position, expected_pos)
        self.assertEqual(self.spaceship.velocity, Vector2.zero())
        self.assertEqual(self.spaceship.rotation, 0.0)
        self.assertFalse(self.spaceship.is_thrusting)
        self.assertTrue(self.spaceship.active)
    
    def test_reset_position_custom(self):
        """Test spaceship reset to custom position."""
        custom_pos = Vector2(200, 300)
        self.spaceship.reset_position(custom_pos)
        
        self.assertEqual(self.spaceship.position, custom_pos)
        self.assertEqual(self.spaceship.velocity, Vector2.zero())
    
    def test_thrust_particles_creation(self):
        """Test thrust particle creation."""
        original_count = len(self.spaceship.thrust_particles)
        
        # Apply thrust to create particles
        self.spaceship.input_thrust = True
        self.spaceship.update(1.0 / 60.0)
        
        # Should have created particles (if pygame is available)
        if PYGAME_AVAILABLE:
            self.assertGreaterEqual(len(self.spaceship.thrust_particles), original_count)
    
    def test_thrust_particles_update(self):
        """Test thrust particle lifetime and cleanup."""
        # Manually add a particle with short lifetime
        self.spaceship.thrust_particles.append({
            'position': Vector2(100, 100),
            'velocity': Vector2(1, 1),
            'lifetime': 0.01,  # Very short lifetime
            'max_lifetime': 0.3
        })
        
        # Update with enough time to expire the particle
        self.spaceship.update(0.02)
        
        # Particle should be removed
        self.assertEqual(len(self.spaceship.thrust_particles), 0)
    
    def test_inactive_spaceship_no_update(self):
        """Test that inactive spaceship doesn't update."""
        self.spaceship.active = False
        self.spaceship.input_thrust = True
        self.spaceship.input_rotate_left = True
        
        original_pos = self.spaceship.position.copy()
        original_vel = self.spaceship.velocity.copy()
        original_rot = self.spaceship.rotation
        
        self.spaceship.update(1.0 / 60.0)
        
        # Nothing should have changed
        self.assertEqual(self.spaceship.position, original_pos)
        self.assertEqual(self.spaceship.velocity, original_vel)
        self.assertEqual(self.spaceship.rotation, original_rot)
    
    def test_render_without_pygame(self):
        """Test that render doesn't crash without pygame."""
        # This test mainly ensures no exceptions are thrown
        self.spaceship.render(self.screen)
        
        # Test with thrusting
        self.spaceship.is_thrusting = True
        self.spaceship.render(self.screen)
    
    @unittest.skipUnless(PYGAME_AVAILABLE, "Pygame not available")
    def test_render_with_pygame(self):
        """Test rendering with pygame available."""
        with patch('pygame.draw.polygon') as mock_polygon:
            self.spaceship.render(self.screen)
            mock_polygon.assert_called()
    
    @unittest.skipUnless(PYGAME_AVAILABLE, "Pygame not available")
    def test_render_thrust_effect(self):
        """Test thrust effect rendering."""
        self.spaceship.is_thrusting = True
        
        with patch('pygame.draw.polygon') as mock_polygon:
            self.spaceship.render(self.screen)
            # Should be called twice: once for ship, once for thrust
            self.assertEqual(mock_polygon.call_count, 2)


if __name__ == '__main__':
    unittest.main()