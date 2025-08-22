import unittest
from unittest.mock import Mock, patch
from objects.game_object import GameObject, PYGAME_AVAILABLE
from utils.vector2 import Vector2
from config import SCREEN_WIDTH, SCREEN_HEIGHT

if PYGAME_AVAILABLE:
    import pygame


class TestGameObject(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        # Initialize pygame for testing if available
        if PYGAME_AVAILABLE:
            pygame.init()
            self.screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        else:
            self.screen = Mock()
    
    def tearDown(self):
        """Clean up after tests."""
        if PYGAME_AVAILABLE:
            pygame.quit()
    
    def test_initialization_defaults(self):
        """Test default initialization."""
        obj = GameObject()
        
        # Should default to center of screen
        expected_pos = Vector2(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.assertEqual(obj.position, expected_pos)
        self.assertEqual(obj.velocity, Vector2.zero())
        self.assertEqual(obj.rotation, 0.0)
        self.assertEqual(obj.radius, 10.0)
        self.assertTrue(obj.active)
    
    def test_initialization_custom(self):
        """Test initialization with custom values."""
        pos = Vector2(100, 200)
        vel = Vector2(5, -3)
        rotation = 45.0
        radius = 15.0
        
        obj = GameObject(pos, vel, rotation, radius)
        
        self.assertEqual(obj.position, pos)
        self.assertEqual(obj.velocity, vel)
        self.assertEqual(obj.rotation, rotation)
        self.assertEqual(obj.radius, radius)
        self.assertTrue(obj.active)
    
    def test_update_movement(self):
        """Test position update based on velocity."""
        obj = GameObject(Vector2(100, 100), Vector2(10, 20))
        dt = 0.1
        
        obj.update(dt)
        
        expected_pos = Vector2(101, 102)  # 100 + 10*0.1, 100 + 20*0.1
        self.assertEqual(obj.position, expected_pos)
    
    def test_update_inactive_object(self):
        """Test that inactive objects don't update."""
        obj = GameObject(Vector2(100, 100), Vector2(10, 20))
        obj.active = False
        original_pos = obj.position.copy()
        
        obj.update(0.1)
        
        self.assertEqual(obj.position, original_pos)
    
    def test_screen_wrapping_horizontal(self):
        """Test horizontal screen wrapping."""
        # Test wrapping from left edge
        obj = GameObject(Vector2(-15, 100), Vector2(-10, 0), radius=10)
        obj.update(0.1)
        self.assertAlmostEqual(obj.position.x, SCREEN_WIDTH + 10, places=5)
        
        # Test wrapping from right edge
        obj = GameObject(Vector2(SCREEN_WIDTH + 15, 100), Vector2(10, 0), radius=10)
        obj.update(0.1)
        self.assertAlmostEqual(obj.position.x, -10, places=5)
    
    def test_screen_wrapping_vertical(self):
        """Test vertical screen wrapping."""
        # Test wrapping from top edge
        obj = GameObject(Vector2(100, -15), Vector2(0, -10), radius=10)
        obj.update(0.1)
        self.assertAlmostEqual(obj.position.y, SCREEN_HEIGHT + 10, places=5)
        
        # Test wrapping from bottom edge
        obj = GameObject(Vector2(100, SCREEN_HEIGHT + 15), Vector2(0, 10), radius=10)
        obj.update(0.1)
        self.assertAlmostEqual(obj.position.y, -10, places=5)
    
    def test_get_bounds(self):
        """Test bounding rectangle calculation."""
        obj = GameObject(Vector2(100, 150), radius=20)
        bounds = obj.get_bounds()
        
        self.assertEqual(bounds.x, 80)  # 100 - 20
        self.assertEqual(bounds.y, 130)  # 150 - 20
        self.assertEqual(bounds.width, 40)  # 20 * 2
        self.assertEqual(bounds.height, 40)  # 20 * 2
    
    def test_destroy_and_is_active(self):
        """Test object destruction and activity status."""
        obj = GameObject()
        
        self.assertTrue(obj.is_active())
        
        obj.destroy()
        
        self.assertFalse(obj.is_active())
        self.assertFalse(obj.active)
    
    def test_get_forward_vector(self):
        """Test forward vector calculation based on rotation."""
        obj = GameObject(rotation=0)
        forward = obj.get_forward_vector()
        self.assertAlmostEqual(forward.x, 1, places=10)
        self.assertAlmostEqual(forward.y, 0, places=10)
        
        obj.rotation = 90
        forward = obj.get_forward_vector()
        self.assertAlmostEqual(forward.x, 0, places=10)
        self.assertAlmostEqual(forward.y, 1, places=10)
    
    def test_distance_to(self):
        """Test distance calculation between objects."""
        obj1 = GameObject(Vector2(0, 0))
        obj2 = GameObject(Vector2(3, 4))
        
        distance = obj1.distance_to(obj2)
        self.assertEqual(distance, 5.0)
        
        # Distance should be symmetric
        self.assertEqual(obj2.distance_to(obj1), distance)
    
    def test_render_inactive_object(self):
        """Test that inactive objects don't render."""
        obj = GameObject()
        obj.active = False
        
        if PYGAME_AVAILABLE:
            # Mock pygame.draw.circle to verify it's not called
            with patch('pygame.draw.circle') as mock_draw:
                obj.render(self.screen)
                mock_draw.assert_not_called()
        else:
            # Just test that render doesn't crash without pygame
            obj.render(self.screen)
    
    def test_render_active_object(self):
        """Test that active objects render."""
        obj = GameObject(Vector2(100, 150), radius=20)
        
        if PYGAME_AVAILABLE:
            # Mock pygame.draw.circle to verify it's called with correct parameters
            with patch('pygame.draw.circle') as mock_draw:
                obj.render(self.screen)
                mock_draw.assert_called_once_with(
                    self.screen, 
                    (255, 255, 255), 
                    (100, 150), 
                    20, 
                    1
                )
        else:
            # Just test that render doesn't crash without pygame
            obj.render(self.screen)
    
    def test_repr(self):
        """Test string representation."""
        obj = GameObject(Vector2(100, 200), Vector2(5, -3), 45.0)
        repr_str = repr(obj)
        
        self.assertIn("GameObject", repr_str)
        self.assertIn("100", repr_str)
        self.assertIn("200", repr_str)
        self.assertIn("45.0", repr_str)


if __name__ == '__main__':
    unittest.main()