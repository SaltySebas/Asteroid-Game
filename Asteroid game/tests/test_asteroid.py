import unittest
import random
from unittest.mock import Mock, patch
from objects.asteroid import Asteroid, AsteroidSize, AsteroidField, PYGAME_AVAILABLE
from utils.vector2 import Vector2
from config import (
    LARGE_ASTEROID_SIZE, MEDIUM_ASTEROID_SIZE, SMALL_ASTEROID_SIZE,
    LARGE_ASTEROID_POINTS, MEDIUM_ASTEROID_POINTS, SMALL_ASTEROID_POINTS,
    ASTEROID_MIN_SPEED, ASTEROID_MAX_SPEED
)

if PYGAME_AVAILABLE:
    import pygame


class TestAsteroid(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        # Use fixed seed for reproducible tests
        random.seed(42)
        
        self.position = Vector2(100, 100)
        self.velocity = Vector2(2, 1)
        self.asteroid = Asteroid(self.position, self.velocity, AsteroidSize.LARGE, 0.0)
        
        if PYGAME_AVAILABLE:
            pygame.init()
            self.screen = pygame.Surface((800, 600))
        else:
            self.screen = Mock()
    
    def tearDown(self):
        """Clean up after tests."""
        if PYGAME_AVAILABLE:
            pygame.quit()
    
    def test_initialization_large(self):
        """Test large asteroid initialization."""
        asteroid = Asteroid(self.position, self.velocity, AsteroidSize.LARGE, 45.0)
        
        self.assertEqual(asteroid.position, self.position)
        self.assertEqual(asteroid.velocity, self.velocity)
        self.assertEqual(asteroid.rotation, 45.0)
        self.assertEqual(asteroid.radius, LARGE_ASTEROID_SIZE)
        self.assertEqual(asteroid.size, AsteroidSize.LARGE)
        self.assertEqual(asteroid.points_value, LARGE_ASTEROID_POINTS)
        self.assertTrue(asteroid.active)
    
    def test_initialization_medium(self):
        """Test medium asteroid initialization."""
        asteroid = Asteroid(self.position, self.velocity, AsteroidSize.MEDIUM)
        
        self.assertEqual(asteroid.radius, MEDIUM_ASTEROID_SIZE)
        self.assertEqual(asteroid.size, AsteroidSize.MEDIUM)
        self.assertEqual(asteroid.points_value, MEDIUM_ASTEROID_POINTS)
    
    def test_initialization_small(self):
        """Test small asteroid initialization."""
        asteroid = Asteroid(self.position, self.velocity, AsteroidSize.SMALL)
        
        self.assertEqual(asteroid.radius, SMALL_ASTEROID_SIZE)
        self.assertEqual(asteroid.size, AsteroidSize.SMALL)
        self.assertEqual(asteroid.points_value, SMALL_ASTEROID_POINTS)
    
    def test_initialization_defaults(self):
        """Test asteroid initialization with default parameters."""
        asteroid = Asteroid()
        
        # Should have random position, velocity, and rotation
        self.assertIsNotNone(asteroid.position)
        self.assertIsNotNone(asteroid.velocity)
        self.assertIsNotNone(asteroid.rotation)
        self.assertEqual(asteroid.size, AsteroidSize.LARGE)  # Default size
        
        # Velocity should be within speed limits
        speed = asteroid.velocity.magnitude()
        self.assertGreaterEqual(speed, ASTEROID_MIN_SPEED)
        self.assertLessEqual(speed, ASTEROID_MAX_SPEED)
    
    def test_update_rotation(self):
        """Test asteroid rotation during update."""
        dt = 1.0 / 60.0
        original_rotation = self.asteroid.rotation
        angular_velocity = self.asteroid.angular_velocity
        
        self.asteroid.update(dt)
        
        expected_rotation = (original_rotation + angular_velocity) % 360
        self.assertAlmostEqual(self.asteroid.rotation, expected_rotation, places=5)
    
    def test_update_movement(self):
        """Test asteroid movement during update."""
        dt = 0.1
        original_pos = self.asteroid.position.copy()
        
        self.asteroid.update(dt)
        
        expected_pos = original_pos + self.velocity * dt
        self.assertEqual(self.asteroid.position, expected_pos)
    
    def test_break_apart_large(self):
        """Test breaking apart a large asteroid."""
        large_asteroid = Asteroid(self.position, self.velocity, AsteroidSize.LARGE)
        
        fragments = large_asteroid.break_apart()
        
        # Should create 2-3 medium fragments
        self.assertGreaterEqual(len(fragments), 2)
        self.assertLessEqual(len(fragments), 3)
        
        for fragment in fragments:
            self.assertEqual(fragment.size, AsteroidSize.MEDIUM)
            self.assertTrue(fragment.is_active())
            # Fragment should be near original position
            distance = large_asteroid.position.distance_to(fragment.position)
            self.assertLess(distance, large_asteroid.radius)
        
        # Original asteroid should be destroyed
        self.assertFalse(large_asteroid.is_active())
    
    def test_break_apart_medium(self):
        """Test breaking apart a medium asteroid."""
        medium_asteroid = Asteroid(self.position, self.velocity, AsteroidSize.MEDIUM)
        
        fragments = medium_asteroid.break_apart()
        
        # Should create 2-3 small fragments
        self.assertGreaterEqual(len(fragments), 2)
        self.assertLessEqual(len(fragments), 3)
        
        for fragment in fragments:
            self.assertEqual(fragment.size, AsteroidSize.SMALL)
            self.assertTrue(fragment.is_active())
        
        # Original asteroid should be destroyed
        self.assertFalse(medium_asteroid.is_active())
    
    def test_break_apart_small(self):
        """Test breaking apart a small asteroid."""
        small_asteroid = Asteroid(self.position, self.velocity, AsteroidSize.SMALL)
        
        fragments = small_asteroid.break_apart()
        
        # Small asteroids don't break apart
        self.assertEqual(len(fragments), 0)
        # Original asteroid should still be destroyed
        self.assertFalse(small_asteroid.is_active())
    
    def test_get_break_fragments(self):
        """Test getting fragment data without actually breaking."""
        large_asteroid = Asteroid(self.position, self.velocity, AsteroidSize.LARGE)
        
        fragment_data = large_asteroid.get_break_fragments()
        
        # Should return fragment information
        self.assertGreaterEqual(len(fragment_data), 2)
        self.assertLessEqual(len(fragment_data), 3)
        
        for data in fragment_data:
            self.assertEqual(data['size'], AsteroidSize.MEDIUM)
            self.assertIn('position_offset', data)
            self.assertIn('velocity_factor', data)
        
        # Original asteroid should still be active
        self.assertTrue(large_asteroid.is_active())
    
    def test_get_break_fragments_small(self):
        """Test getting fragment data for small asteroid."""
        small_asteroid = Asteroid(self.position, self.velocity, AsteroidSize.SMALL)
        
        fragment_data = small_asteroid.get_break_fragments()
        
        # Small asteroids don't fragment
        self.assertEqual(len(fragment_data), 0)
    
    def test_size_query_methods(self):
        """Test size query methods."""
        large = Asteroid(size=AsteroidSize.LARGE)
        medium = Asteroid(size=AsteroidSize.MEDIUM)
        small = Asteroid(size=AsteroidSize.SMALL)
        
        # Test is_large
        self.assertTrue(large.is_large())
        self.assertFalse(medium.is_large())
        self.assertFalse(small.is_large())
        
        # Test is_medium
        self.assertFalse(large.is_medium())
        self.assertTrue(medium.is_medium())
        self.assertFalse(small.is_medium())
        
        # Test is_small
        self.assertFalse(large.is_small())
        self.assertFalse(medium.is_small())
        self.assertTrue(small.is_small())
    
    def test_get_size_name(self):
        """Test getting size name as string."""
        large = Asteroid(size=AsteroidSize.LARGE)
        medium = Asteroid(size=AsteroidSize.MEDIUM)
        small = Asteroid(size=AsteroidSize.SMALL)
        
        self.assertEqual(large.get_size_name(), "large")
        self.assertEqual(medium.get_size_name(), "medium")
        self.assertEqual(small.get_size_name(), "small")
    
    def test_shape_vertices_generation(self):
        """Test that shape vertices are generated."""
        asteroid = Asteroid()
        
        self.assertIsNotNone(asteroid.shape_vertices)
        self.assertGreaterEqual(len(asteroid.shape_vertices), 8)
        self.assertLessEqual(len(asteroid.shape_vertices), 12)
        
        # All vertices should be Vector2 objects
        for vertex in asteroid.shape_vertices:
            self.assertIsInstance(vertex, Vector2)
    
    def test_random_edge_position_generation(self):
        """Test random edge position generation."""
        # Test multiple generations to ensure variety
        positions = []
        for _ in range(20):
            asteroid = Asteroid()
            positions.append(asteroid.position)
        
        # Should have positions at different edges
        # (This is probabilistic, but with 20 samples should be diverse)
        x_coords = [pos.x for pos in positions]
        y_coords = [pos.y for pos in positions]
        
        # Should have some variety in positions
        self.assertGreater(max(x_coords) - min(x_coords), 100)
        self.assertGreater(max(y_coords) - min(y_coords), 100)
    
    def test_inactive_asteroid_no_update(self):
        """Test that inactive asteroids don't update."""
        self.asteroid.active = False
        original_pos = self.asteroid.position.copy()
        original_rot = self.asteroid.rotation
        
        self.asteroid.update(0.1)
        
        self.assertEqual(self.asteroid.position, original_pos)
        self.assertEqual(self.asteroid.rotation, original_rot)
    
    def test_render_without_pygame(self):
        """Test that render doesn't crash without pygame."""
        # This test mainly ensures no exceptions are thrown
        self.asteroid.render(self.screen)
    
    @unittest.skipUnless(PYGAME_AVAILABLE, "Pygame not available")
    def test_render_with_pygame(self):
        """Test rendering with pygame available."""
        with patch('pygame.draw.polygon') as mock_polygon:
            self.asteroid.render(self.screen)
            mock_polygon.assert_called()
    
    def test_repr(self):
        """Test string representation."""
        repr_str = repr(self.asteroid)
        self.assertIn("Asteroid", repr_str)
        self.assertIn("large", repr_str)
        self.assertIn("pos=", repr_str)
        self.assertIn("vel=", repr_str)


class TestAsteroidField(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        self.field = AsteroidField(max_asteroids=10)
        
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
        """Test asteroid field initialization."""
        field = AsteroidField(max_asteroids=15)
        
        self.assertEqual(field.max_asteroids, 15)
        self.assertEqual(len(field.asteroids), 0)
        self.assertEqual(field.wave_number, 1)
    
    def test_spawn_wave_default(self):
        """Test spawning a wave with default parameters."""
        self.field.spawn_wave()
        
        # Should spawn wave_number + 3 = 4 large asteroids
        self.assertEqual(self.field.get_count(), 4)
        
        active_asteroids = self.field.get_active_asteroids()
        for asteroid in active_asteroids:
            self.assertEqual(asteroid.size, AsteroidSize.LARGE)
    
    def test_spawn_wave_custom_count(self):
        """Test spawning a wave with custom asteroid count."""
        self.field.spawn_wave(num_large_asteroids=6)
        
        self.assertEqual(self.field.get_count(), 6)
    
    def test_spawn_wave_respects_capacity(self):
        """Test that spawn_wave respects maximum capacity."""
        small_field = AsteroidField(max_asteroids=2)
        small_field.spawn_wave(num_large_asteroids=5)
        
        # Should only spawn 2 asteroids due to capacity limit
        self.assertEqual(small_field.get_count(), 2)
    
    def test_add_asteroid_success(self):
        """Test adding asteroid to field."""
        asteroid = Asteroid(Vector2(100, 100), Vector2(1, 1), AsteroidSize.MEDIUM)
        
        result = self.field.add_asteroid(asteroid)
        
        self.assertTrue(result)
        self.assertEqual(self.field.get_count(), 1)
        self.assertIn(asteroid, self.field.asteroids)
    
    def test_add_asteroid_at_capacity(self):
        """Test adding asteroid when at capacity."""
        # Fill field to capacity
        for i in range(self.field.max_asteroids):
            asteroid = Asteroid(Vector2(i * 10, 100), Vector2(1, 1), AsteroidSize.SMALL)
            self.field.add_asteroid(asteroid)
        
        # Try to add one more
        extra_asteroid = Asteroid(Vector2(200, 200), Vector2(1, 1), AsteroidSize.SMALL)
        result = self.field.add_asteroid(extra_asteroid)
        
        self.assertFalse(result)
        self.assertEqual(self.field.get_count(), self.field.max_asteroids)
        self.assertNotIn(extra_asteroid, self.field.asteroids)
    
    def test_break_asteroid(self):
        """Test breaking an asteroid in the field."""
        large_asteroid = Asteroid(Vector2(100, 100), Vector2(1, 1), AsteroidSize.LARGE)
        self.field.add_asteroid(large_asteroid)
        
        fragments = self.field.break_asteroid(large_asteroid)
        
        # Should have created fragments
        self.assertGreaterEqual(len(fragments), 2)
        self.assertLessEqual(len(fragments), 3)
        
        # Original asteroid should be destroyed, fragments should be added
        self.assertFalse(large_asteroid.is_active())
        
        # Total count should be the number of fragments
        self.assertEqual(self.field.get_count(), len(fragments))
        
        for fragment in fragments:
            self.assertEqual(fragment.size, AsteroidSize.MEDIUM)
            self.assertIn(fragment, self.field.asteroids)
    
    def test_break_asteroid_respects_capacity(self):
        """Test that breaking asteroid respects field capacity."""
        # Fill field almost to capacity
        for i in range(self.field.max_asteroids - 1):
            asteroid = Asteroid(Vector2(i * 10, 100), Vector2(1, 1), AsteroidSize.SMALL)
            self.field.add_asteroid(asteroid)
        
        # Add one large asteroid
        large_asteroid = Asteroid(Vector2(500, 100), Vector2(1, 1), AsteroidSize.LARGE)
        self.field.add_asteroid(large_asteroid)
        
        # Break the large asteroid - should only add fragments up to capacity
        fragments = self.field.break_asteroid(large_asteroid)
        
        # Should not exceed capacity
        self.assertLessEqual(self.field.get_count(), self.field.max_asteroids)
    
    def test_update_asteroids(self):
        """Test updating all asteroids in the field."""
        # Add some asteroids
        for i in range(3):
            asteroid = Asteroid(Vector2(i * 50, 100), Vector2(1, 0), AsteroidSize.MEDIUM)
            self.field.add_asteroid(asteroid)
        
        original_positions = [a.position.copy() for a in self.field.asteroids]
        
        self.field.update(0.1)
        
        # All asteroids should have moved
        for i, asteroid in enumerate(self.field.asteroids):
            self.assertNotEqual(asteroid.position, original_positions[i])
    
    def test_update_removes_inactive_asteroids(self):
        """Test that inactive asteroids are removed during update."""
        asteroid = Asteroid(Vector2(100, 100), Vector2(1, 1), AsteroidSize.SMALL)
        self.field.add_asteroid(asteroid)
        
        # Manually deactivate asteroid
        asteroid.active = False
        
        self.field.update(0.1)
        
        # Asteroid should be removed from field
        self.assertEqual(self.field.get_count(), 0)
        self.assertNotIn(asteroid, self.field.asteroids)
    
    def test_is_wave_complete(self):
        """Test wave completion detection."""
        # Empty field should be complete
        self.assertTrue(self.field.is_wave_complete())
        
        # Add asteroid
        asteroid = Asteroid(Vector2(100, 100), Vector2(1, 1), AsteroidSize.LARGE)
        self.field.add_asteroid(asteroid)
        
        # Should not be complete
        self.assertFalse(self.field.is_wave_complete())
        
        # Destroy asteroid
        asteroid.destroy()
        self.field.update(0.01)  # Update to remove inactive asteroids
        
        # Should be complete again
        self.assertTrue(self.field.is_wave_complete())
    
    def test_advance_wave(self):
        """Test advancing to next wave."""
        original_wave = self.field.wave_number
        
        self.field.advance_wave()
        
        self.assertEqual(self.field.wave_number, original_wave + 1)
        # Should have spawned new asteroids
        self.assertGreater(self.field.get_count(), 0)
    
    def test_get_asteroids_by_size(self):
        """Test filtering asteroids by size."""
        # Add asteroids of different sizes
        large = Asteroid(Vector2(100, 100), Vector2(1, 1), AsteroidSize.LARGE)
        medium = Asteroid(Vector2(200, 100), Vector2(1, 1), AsteroidSize.MEDIUM)
        small = Asteroid(Vector2(300, 100), Vector2(1, 1), AsteroidSize.SMALL)
        
        self.field.add_asteroid(large)
        self.field.add_asteroid(medium)
        self.field.add_asteroid(small)
        
        # Test filtering
        large_asteroids = self.field.get_asteroids_by_size(AsteroidSize.LARGE)
        medium_asteroids = self.field.get_asteroids_by_size(AsteroidSize.MEDIUM)
        small_asteroids = self.field.get_asteroids_by_size(AsteroidSize.SMALL)
        
        self.assertEqual(len(large_asteroids), 1)
        self.assertEqual(len(medium_asteroids), 1)
        self.assertEqual(len(small_asteroids), 1)
        
        self.assertIn(large, large_asteroids)
        self.assertIn(medium, medium_asteroids)
        self.assertIn(small, small_asteroids)
    
    def test_get_total_points_value(self):
        """Test calculating total points value."""
        # Add asteroids with known point values
        large = Asteroid(Vector2(100, 100), Vector2(1, 1), AsteroidSize.LARGE)
        medium = Asteroid(Vector2(200, 100), Vector2(1, 1), AsteroidSize.MEDIUM)
        small = Asteroid(Vector2(300, 100), Vector2(1, 1), AsteroidSize.SMALL)
        
        self.field.add_asteroid(large)
        self.field.add_asteroid(medium)
        self.field.add_asteroid(small)
        
        expected_total = LARGE_ASTEROID_POINTS + MEDIUM_ASTEROID_POINTS + SMALL_ASTEROID_POINTS
        self.assertEqual(self.field.get_total_points_value(), expected_total)
    
    def test_spawn_asteroid_at_position(self):
        """Test spawning asteroid at specific position."""
        position = Vector2(150, 250)
        velocity = Vector2(3, -2)
        
        asteroid = self.field.spawn_asteroid_at_position(
            position, AsteroidSize.MEDIUM, velocity
        )
        
        self.assertIsNotNone(asteroid)
        self.assertEqual(asteroid.position, position)
        self.assertEqual(asteroid.velocity, velocity)
        self.assertEqual(asteroid.size, AsteroidSize.MEDIUM)
        self.assertEqual(self.field.get_count(), 1)
    
    def test_spawn_asteroid_at_position_at_capacity(self):
        """Test spawning asteroid when at capacity."""
        # Fill field to capacity
        for i in range(self.field.max_asteroids):
            self.field.add_asteroid(Asteroid(Vector2(i * 10, 100), Vector2(1, 1), AsteroidSize.SMALL))
        
        # Try to spawn one more
        asteroid = self.field.spawn_asteroid_at_position(Vector2(500, 500))
        
        self.assertIsNone(asteroid)
        self.assertEqual(self.field.get_count(), self.field.max_asteroids)
    
    def test_clear_all(self):
        """Test clearing all asteroids."""
        # Add some asteroids
        for i in range(5):
            asteroid = Asteroid(Vector2(i * 50, 100), Vector2(1, 1), AsteroidSize.SMALL)
            self.field.add_asteroid(asteroid)
        
        self.assertEqual(self.field.get_count(), 5)
        
        self.field.clear_all()
        
        self.assertEqual(self.field.get_count(), 0)
        self.assertEqual(len(self.field.asteroids), 0)
    
    def test_render_all_asteroids(self):
        """Test rendering all asteroids."""
        # Add some asteroids
        for i in range(3):
            asteroid = Asteroid(Vector2(i * 50, 100), Vector2(1, 1), AsteroidSize.SMALL)
            self.field.add_asteroid(asteroid)
        
        # This test mainly ensures no exceptions are thrown
        self.field.render(self.screen)


if __name__ == '__main__':
    unittest.main()