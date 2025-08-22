import unittest
import time
from unittest.mock import Mock, patch
from objects.projectile import Projectile, ProjectileManager, PYGAME_AVAILABLE
from objects.spaceship import Spaceship
from utils.vector2 import Vector2
from config import PROJECTILE_SPEED, PROJECTILE_LIFETIME, PROJECTILE_SIZE

if PYGAME_AVAILABLE:
    import pygame


class TestProjectile(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        self.position = Vector2(100, 100)
        self.velocity = Vector2(5, 0)
        self.projectile = Projectile(self.position, self.velocity)
        
        if PYGAME_AVAILABLE:
            pygame.init()
            self.screen = pygame.Surface((800, 600))
        else:
            self.screen = Mock()
    
    def tearDown(self):
        """Clean up after tests."""
        if PYGAME_AVAILABLE:
            pygame.quit()
    
    def test_initialization_with_velocity(self):
        """Test projectile initialization with explicit velocity."""
        pos = Vector2(50, 75)
        vel = Vector2(3, 4)
        proj = Projectile(pos, vel, 45.0)
        
        self.assertEqual(proj.position, pos)
        self.assertEqual(proj.velocity, vel)
        self.assertEqual(proj.rotation, 45.0)
        self.assertEqual(proj.radius, PROJECTILE_SIZE)
        self.assertEqual(proj.lifetime, PROJECTILE_LIFETIME)
        self.assertTrue(proj.active)
    
    def test_initialization_without_velocity(self):
        """Test projectile initialization with velocity calculated from rotation."""
        pos = Vector2(50, 75)
        rotation = 90.0  # Pointing down
        proj = Projectile(pos, rotation=rotation)
        
        self.assertEqual(proj.position, pos)
        self.assertEqual(proj.rotation, rotation)
        
        # Velocity should be pointing down with PROJECTILE_SPEED magnitude
        expected_vel = Vector2.from_angle(rotation, PROJECTILE_SPEED)
        self.assertAlmostEqual(proj.velocity.x, expected_vel.x, places=5)
        self.assertAlmostEqual(proj.velocity.y, expected_vel.y, places=5)
        self.assertAlmostEqual(proj.velocity.magnitude(), PROJECTILE_SPEED, places=5)
    
    def test_update_movement(self):
        """Test projectile movement during update."""
        dt = 0.1
        original_pos = self.projectile.position.copy()
        
        self.projectile.update(dt)
        
        expected_pos = original_pos + self.velocity * dt
        self.assertEqual(self.projectile.position, expected_pos)
    
    def test_lifetime_decrease(self):
        """Test that lifetime decreases during update."""
        dt = 0.1
        original_lifetime = self.projectile.lifetime
        
        self.projectile.update(dt)
        
        self.assertAlmostEqual(self.projectile.lifetime, original_lifetime - dt, places=5)
    
    def test_expiration_by_lifetime(self):
        """Test projectile expiration when lifetime reaches zero."""
        # Set very short lifetime
        self.projectile.lifetime = 0.01
        
        self.projectile.update(0.02)  # Update with more time than lifetime
        
        self.assertFalse(self.projectile.is_active())
    
    def test_expiration_by_time(self):
        """Test projectile expiration using is_expired method."""
        # Mock creation time to be in the past
        past_time = time.time() - PROJECTILE_LIFETIME - 1
        self.projectile.creation_time = past_time
        
        self.assertTrue(self.projectile.is_expired())
        
        self.projectile.update(0.01)
        self.assertFalse(self.projectile.is_active())
    
    def test_screen_boundary_destruction(self):
        """Test projectile destruction at screen boundaries."""
        # Move projectile far off screen
        self.projectile.position = Vector2(-100, 100)
        
        self.projectile.update(0.01)
        
        self.assertFalse(self.projectile.is_active())
    
    def test_screen_boundary_all_edges(self):
        """Test projectile destruction at all screen edges."""
        test_positions = [
            Vector2(-100, 100),    # Left edge
            Vector2(900, 100),     # Right edge
            Vector2(100, -100),    # Top edge
            Vector2(100, 700)      # Bottom edge
        ]
        
        for pos in test_positions:
            proj = Projectile(pos, Vector2(1, 1))
            proj.update(0.01)
            self.assertFalse(proj.is_active(), f"Projectile at {pos} should be destroyed")
    
    def test_get_age(self):
        """Test projectile age calculation."""
        # Mock creation time
        past_time = time.time() - 1.5
        self.projectile.creation_time = past_time
        
        age = self.projectile.get_age()
        self.assertAlmostEqual(age, 1.5, places=1)
    
    def test_get_lifetime_ratio(self):
        """Test lifetime ratio calculation."""
        # Test full lifetime
        self.projectile.lifetime = self.projectile.max_lifetime
        self.assertAlmostEqual(self.projectile.get_lifetime_ratio(), 1.0, places=5)
        
        # Test half lifetime
        self.projectile.lifetime = self.projectile.max_lifetime * 0.5
        self.assertAlmostEqual(self.projectile.get_lifetime_ratio(), 0.5, places=5)
        
        # Test expired
        self.projectile.lifetime = 0
        self.assertAlmostEqual(self.projectile.get_lifetime_ratio(), 0.0, places=5)
    
    def test_get_remaining_distance(self):
        """Test remaining distance calculation."""
        speed = 10.0
        lifetime = 2.0
        proj = Projectile(Vector2(0, 0), Vector2(speed, 0))
        proj.lifetime = lifetime
        
        expected_distance = speed * lifetime
        self.assertAlmostEqual(proj.get_remaining_distance(), expected_distance, places=5)
    
    def test_will_hit_position_direct_hit(self):
        """Test will_hit_position for direct hit."""
        # Projectile moving right, target directly ahead and reachable
        proj = Projectile(Vector2(0, 0), Vector2(10, 0))
        target = Vector2(20, 0)  # Closer target that can be reached in 3 seconds
        
        self.assertTrue(proj.will_hit_position(target, tolerance=1.0))
    
    def test_will_hit_position_near_miss(self):
        """Test will_hit_position for near miss within tolerance."""
        # Projectile moving right, target slightly off path and reachable
        proj = Projectile(Vector2(0, 0), Vector2(10, 0))
        target = Vector2(20, 3)  # 3 pixels off path, closer target
        
        self.assertTrue(proj.will_hit_position(target, tolerance=5.0))
        self.assertFalse(proj.will_hit_position(target, tolerance=2.0))
    
    def test_will_hit_position_behind_projectile(self):
        """Test will_hit_position for target behind projectile."""
        # Projectile moving right, target behind
        proj = Projectile(Vector2(50, 0), Vector2(10, 0))
        target = Vector2(0, 0)
        
        self.assertFalse(proj.will_hit_position(target, tolerance=10.0))
    
    def test_will_hit_position_too_far(self):
        """Test will_hit_position for target too far to reach."""
        # Projectile with short lifetime
        proj = Projectile(Vector2(0, 0), Vector2(10, 0))
        proj.lifetime = 1.0  # Can only travel 10 pixels
        target = Vector2(100, 0)  # 100 pixels away
        
        self.assertFalse(proj.will_hit_position(target, tolerance=1.0))
    
    def test_will_hit_position_zero_velocity(self):
        """Test will_hit_position with zero velocity."""
        proj = Projectile(Vector2(0, 0), Vector2(0, 0))
        target = Vector2(10, 0)
        
        self.assertFalse(proj.will_hit_position(target, tolerance=1.0))
    
    def test_create_from_spaceship_success(self):
        """Test creating projectile from spaceship."""
        spaceship = Spaceship(Vector2(100, 100))
        
        projectile = Projectile.create_from_spaceship(spaceship)
        
        self.assertIsNotNone(projectile)
        self.assertIsInstance(projectile, Projectile)
        # Projectile should be near spaceship position
        distance = spaceship.position.distance_to(projectile.position)
        self.assertLess(distance, spaceship.radius + 5)
    
    def test_create_from_spaceship_cooldown(self):
        """Test creating projectile from spaceship on cooldown."""
        spaceship = Spaceship(Vector2(100, 100))
        
        # Fire first projectile
        first_proj = Projectile.create_from_spaceship(spaceship)
        self.assertIsNotNone(first_proj)
        
        # Try to fire immediately again - should fail due to cooldown
        second_proj = Projectile.create_from_spaceship(spaceship)
        self.assertIsNone(second_proj)
    
    def test_inactive_projectile_no_update(self):
        """Test that inactive projectiles don't update."""
        self.projectile.active = False
        original_pos = self.projectile.position.copy()
        original_lifetime = self.projectile.lifetime
        
        self.projectile.update(0.1)
        
        self.assertEqual(self.projectile.position, original_pos)
        self.assertEqual(self.projectile.lifetime, original_lifetime)
    
    def test_render_without_pygame(self):
        """Test that render doesn't crash without pygame."""
        # This test mainly ensures no exceptions are thrown
        self.projectile.render(self.screen)
    
    @unittest.skipUnless(PYGAME_AVAILABLE, "Pygame not available")
    def test_render_with_pygame(self):
        """Test rendering with pygame available."""
        with patch('pygame.draw.circle') as mock_circle:
            self.projectile.render(self.screen)
            mock_circle.assert_called()
    
    def test_repr(self):
        """Test string representation."""
        repr_str = repr(self.projectile)
        self.assertIn("Projectile", repr_str)
        self.assertIn("pos=", repr_str)
        self.assertIn("vel=", repr_str)
        self.assertIn("lifetime=", repr_str)


class TestProjectileManager(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        self.manager = ProjectileManager(max_projectiles=5)
        self.spaceship = Spaceship(Vector2(100, 100))
        
        if PYGAME_AVAILABLE:
            pygame.init()
            self.screen = pygame.Surface((800, 600))
        else:
            self.screen = Mock()
    
    def tearDown(self):
        """Clean up after tests."""
        if PYGAME_AVAILABLE:
            pygame.quit()
    
    def test_initialization(self):
        """Test manager initialization."""
        manager = ProjectileManager(max_projectiles=10)
        
        self.assertEqual(manager.max_projectiles, 10)
        self.assertEqual(len(manager.projectiles), 0)
        self.assertTrue(manager.can_fire())
    
    def test_add_projectile_success(self):
        """Test adding projectile to manager."""
        projectile = Projectile(Vector2(50, 50), Vector2(5, 0))
        
        result = self.manager.add_projectile(projectile)
        
        self.assertTrue(result)
        self.assertEqual(self.manager.get_count(), 1)
        self.assertIn(projectile, self.manager.projectiles)
    
    def test_add_projectile_at_capacity(self):
        """Test adding projectile when at maximum capacity."""
        # Fill manager to capacity
        for i in range(self.manager.max_projectiles):
            proj = Projectile(Vector2(i * 10, 50), Vector2(5, 0))
            self.manager.add_projectile(proj)
        
        # Try to add one more
        extra_proj = Projectile(Vector2(100, 100), Vector2(5, 0))
        result = self.manager.add_projectile(extra_proj)
        
        self.assertFalse(result)
        self.assertEqual(self.manager.get_count(), self.manager.max_projectiles)
        self.assertNotIn(extra_proj, self.manager.projectiles)
    
    def test_fire_from_spaceship_success(self):
        """Test firing projectile from spaceship."""
        result = self.manager.fire_from_spaceship(self.spaceship)
        
        self.assertTrue(result)
        self.assertEqual(self.manager.get_count(), 1)
    
    def test_fire_from_spaceship_at_capacity(self):
        """Test firing when manager is at capacity."""
        # Fill manager to capacity
        for i in range(self.manager.max_projectiles):
            self.manager.fire_from_spaceship(self.spaceship)
            # Reset spaceship cooldown for next shot
            self.spaceship.last_fire_time = 0
        
        # Try to fire one more
        result = self.manager.fire_from_spaceship(self.spaceship)
        
        self.assertFalse(result)
        self.assertEqual(self.manager.get_count(), self.manager.max_projectiles)
    
    def test_fire_from_spaceship_cooldown(self):
        """Test firing when spaceship is on cooldown."""
        # Fire first projectile
        result1 = self.manager.fire_from_spaceship(self.spaceship)
        self.assertTrue(result1)
        
        # Try to fire immediately again
        result2 = self.manager.fire_from_spaceship(self.spaceship)
        self.assertFalse(result2)
        self.assertEqual(self.manager.get_count(), 1)
    
    def test_update_projectiles(self):
        """Test updating all projectiles."""
        # Add some projectiles
        for i in range(3):
            proj = Projectile(Vector2(i * 50, 50), Vector2(5, 0))
            self.manager.add_projectile(proj)
        
        original_positions = [p.position.copy() for p in self.manager.projectiles]
        
        self.manager.update(0.1)
        
        # All projectiles should have moved
        for i, proj in enumerate(self.manager.projectiles):
            self.assertNotEqual(proj.position, original_positions[i])
    
    def test_update_removes_expired_projectiles(self):
        """Test that expired projectiles are removed during update."""
        # Add projectile with very short lifetime
        proj = Projectile(Vector2(50, 50), Vector2(5, 0))
        proj.lifetime = 0.01
        self.manager.add_projectile(proj)
        
        self.assertEqual(self.manager.get_count(), 1)
        
        # Update with more time than lifetime
        self.manager.update(0.02)
        
        self.assertEqual(self.manager.get_count(), 0)
    
    def test_get_active_projectiles(self):
        """Test getting active projectiles."""
        # Add some projectiles
        active_proj = Projectile(Vector2(50, 50), Vector2(5, 0))
        inactive_proj = Projectile(Vector2(100, 100), Vector2(3, 0))
        inactive_proj.active = False
        
        self.manager.add_projectile(active_proj)
        self.manager.add_projectile(inactive_proj)
        
        active_list = self.manager.get_active_projectiles()
        
        self.assertEqual(len(active_list), 1)
        self.assertIn(active_proj, active_list)
        self.assertNotIn(inactive_proj, active_list)
    
    def test_clear_all(self):
        """Test clearing all projectiles."""
        # Add some projectiles
        for i in range(3):
            proj = Projectile(Vector2(i * 50, 50), Vector2(5, 0))
            self.manager.add_projectile(proj)
        
        self.assertEqual(self.manager.get_count(), 3)
        
        self.manager.clear_all()
        
        self.assertEqual(self.manager.get_count(), 0)
        self.assertEqual(len(self.manager.projectiles), 0)
    
    def test_can_fire(self):
        """Test can_fire method."""
        self.assertTrue(self.manager.can_fire())
        
        # Fill to capacity
        for i in range(self.manager.max_projectiles):
            proj = Projectile(Vector2(i * 10, 50), Vector2(5, 0))
            self.manager.add_projectile(proj)
        
        self.assertFalse(self.manager.can_fire())
    
    def test_render_all_projectiles(self):
        """Test rendering all projectiles."""
        # Add some projectiles
        for i in range(3):
            proj = Projectile(Vector2(i * 50, 50), Vector2(5, 0))
            self.manager.add_projectile(proj)
        
        # This test mainly ensures no exceptions are thrown
        self.manager.render(self.screen)
    
    @unittest.skipUnless(PYGAME_AVAILABLE, "Pygame not available")
    def test_render_with_pygame(self):
        """Test rendering with pygame available."""
        proj = Projectile(Vector2(50, 50), Vector2(5, 0))
        self.manager.add_projectile(proj)
        
        with patch('pygame.draw.circle') as mock_circle:
            self.manager.render(self.screen)
            mock_circle.assert_called()


if __name__ == '__main__':
    unittest.main()