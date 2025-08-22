import unittest
import math
from utils.vector2 import Vector2


class TestVector2(unittest.TestCase):
    
    def test_initialization(self):
        """Test vector initialization."""
        v1 = Vector2()
        self.assertEqual(v1.x, 0.0)
        self.assertEqual(v1.y, 0.0)
        
        v2 = Vector2(3, 4)
        self.assertEqual(v2.x, 3.0)
        self.assertEqual(v2.y, 4.0)
        
        v3 = Vector2(3.5, -2.1)
        self.assertEqual(v3.x, 3.5)
        self.assertEqual(v3.y, -2.1)
    
    def test_equality(self):
        """Test vector equality comparison."""
        v1 = Vector2(3, 4)
        v2 = Vector2(3, 4)
        v3 = Vector2(3, 5)
        
        self.assertEqual(v1, v2)
        self.assertNotEqual(v1, v3)
        self.assertNotEqual(v1, "not a vector")
    
    def test_addition(self):
        """Test vector addition."""
        v1 = Vector2(3, 4)
        v2 = Vector2(1, 2)
        result = v1 + v2
        
        self.assertEqual(result, Vector2(4, 6))
        # Original vectors should be unchanged
        self.assertEqual(v1, Vector2(3, 4))
        self.assertEqual(v2, Vector2(1, 2))
    
    def test_subtraction(self):
        """Test vector subtraction."""
        v1 = Vector2(5, 7)
        v2 = Vector2(2, 3)
        result = v1 - v2
        
        self.assertEqual(result, Vector2(3, 4))
    
    def test_multiplication(self):
        """Test scalar multiplication."""
        v = Vector2(3, 4)
        result1 = v * 2
        result2 = 2 * v
        
        expected = Vector2(6, 8)
        self.assertEqual(result1, expected)
        self.assertEqual(result2, expected)
    
    def test_division(self):
        """Test scalar division."""
        v = Vector2(6, 8)
        result = v / 2
        
        self.assertEqual(result, Vector2(3, 4))
        
        # Test division by zero
        with self.assertRaises(ValueError):
            v / 0
    
    def test_magnitude(self):
        """Test magnitude calculation."""
        v1 = Vector2(3, 4)
        self.assertEqual(v1.magnitude(), 5.0)
        
        v2 = Vector2(0, 0)
        self.assertEqual(v2.magnitude(), 0.0)
        
        v3 = Vector2(-3, -4)
        self.assertEqual(v3.magnitude(), 5.0)
    
    def test_magnitude_squared(self):
        """Test squared magnitude calculation."""
        v = Vector2(3, 4)
        self.assertEqual(v.magnitude_squared(), 25.0)
    
    def test_normalize(self):
        """Test vector normalization."""
        v1 = Vector2(3, 4)
        normalized = v1.normalize()
        
        self.assertAlmostEqual(normalized.magnitude(), 1.0, places=10)
        self.assertAlmostEqual(normalized.x, 0.6, places=10)
        self.assertAlmostEqual(normalized.y, 0.8, places=10)
        
        # Original vector should be unchanged
        self.assertEqual(v1, Vector2(3, 4))
        
        # Test zero vector normalization
        zero = Vector2(0, 0)
        normalized_zero = zero.normalize()
        self.assertEqual(normalized_zero, Vector2(0, 0))
    
    def test_normalize_in_place(self):
        """Test in-place vector normalization."""
        v = Vector2(3, 4)
        v.normalize_in_place()
        
        self.assertAlmostEqual(v.magnitude(), 1.0, places=10)
        self.assertAlmostEqual(v.x, 0.6, places=10)
        self.assertAlmostEqual(v.y, 0.8, places=10)
    
    def test_rotate(self):
        """Test vector rotation."""
        v = Vector2(1, 0)
        
        # Rotate 90 degrees
        rotated = v.rotate(90)
        self.assertAlmostEqual(rotated.x, 0, places=10)
        self.assertAlmostEqual(rotated.y, 1, places=10)
        
        # Rotate 180 degrees
        rotated = v.rotate(180)
        self.assertAlmostEqual(rotated.x, -1, places=10)
        self.assertAlmostEqual(rotated.y, 0, places=10)
        
        # Original vector should be unchanged
        self.assertEqual(v, Vector2(1, 0))
    
    def test_rotate_in_place(self):
        """Test in-place vector rotation."""
        v = Vector2(1, 0)
        v.rotate_in_place(90)
        
        self.assertAlmostEqual(v.x, 0, places=10)
        self.assertAlmostEqual(v.y, 1, places=10)
    
    def test_distance_to(self):
        """Test distance calculation."""
        v1 = Vector2(0, 0)
        v2 = Vector2(3, 4)
        
        distance = v1.distance_to(v2)
        self.assertEqual(distance, 5.0)
        
        # Distance should be symmetric
        self.assertEqual(v2.distance_to(v1), distance)
    
    def test_distance_squared_to(self):
        """Test squared distance calculation."""
        v1 = Vector2(0, 0)
        v2 = Vector2(3, 4)
        
        distance_sq = v1.distance_squared_to(v2)
        self.assertEqual(distance_sq, 25.0)
    
    def test_dot_product(self):
        """Test dot product calculation."""
        v1 = Vector2(2, 3)
        v2 = Vector2(4, 5)
        
        dot = v1.dot(v2)
        self.assertEqual(dot, 23.0)  # 2*4 + 3*5 = 8 + 15 = 23
        
        # Perpendicular vectors should have dot product of 0
        v3 = Vector2(1, 0)
        v4 = Vector2(0, 1)
        self.assertEqual(v3.dot(v4), 0.0)
    
    def test_cross_product(self):
        """Test 2D cross product calculation."""
        v1 = Vector2(2, 3)
        v2 = Vector2(4, 5)
        
        cross = v1.cross(v2)
        self.assertEqual(cross, -2.0)  # 2*5 - 3*4 = 10 - 12 = -2
    
    def test_angle_to(self):
        """Test angle calculation between vectors."""
        v1 = Vector2(1, 0)
        v2 = Vector2(0, 1)
        
        angle = v1.angle_to(v2)
        self.assertAlmostEqual(angle, 90.0, places=10)
        
        # Test with zero vector
        zero = Vector2(0, 0)
        angle_to_zero = v1.angle_to(zero)
        self.assertEqual(angle_to_zero, 0)
    
    def test_copy(self):
        """Test vector copying."""
        v1 = Vector2(3, 4)
        v2 = v1.copy()
        
        self.assertEqual(v1, v2)
        self.assertIsNot(v1, v2)  # Should be different objects
        
        # Modifying copy shouldn't affect original
        v2.x = 5
        self.assertEqual(v1.x, 3)
    
    def test_from_angle(self):
        """Test creating vector from angle."""
        v1 = Vector2.from_angle(0)
        self.assertAlmostEqual(v1.x, 1, places=10)
        self.assertAlmostEqual(v1.y, 0, places=10)
        
        v2 = Vector2.from_angle(90)
        self.assertAlmostEqual(v2.x, 0, places=10)
        self.assertAlmostEqual(v2.y, 1, places=10)
        
        v3 = Vector2.from_angle(45, 2)
        expected_val = math.sqrt(2)
        self.assertAlmostEqual(v3.x, expected_val, places=10)
        self.assertAlmostEqual(v3.y, expected_val, places=10)
    
    def test_static_vectors(self):
        """Test static vector creation methods."""
        self.assertEqual(Vector2.zero(), Vector2(0, 0))
        self.assertEqual(Vector2.up(), Vector2(0, -1))
        self.assertEqual(Vector2.down(), Vector2(0, 1))
        self.assertEqual(Vector2.left(), Vector2(-1, 0))
        self.assertEqual(Vector2.right(), Vector2(1, 0))
    
    def test_repr(self):
        """Test string representation."""
        v = Vector2(3.5, -2.1)
        self.assertEqual(repr(v), "Vector2(3.5, -2.1)")


if __name__ == '__main__':
    unittest.main()