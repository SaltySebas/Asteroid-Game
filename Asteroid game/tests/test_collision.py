import unittest
from objects.game_object import GameObject
from utils.collision import CollisionDetector
from utils.vector2 import Vector2


class TestCollisionDetector(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        self.obj1 = GameObject(Vector2(0, 0), radius=10)
        self.obj2 = GameObject(Vector2(20, 0), radius=10)  # Just touching (distance 20, sum of radii 20)
        self.obj3 = GameObject(Vector2(50, 0), radius=10)  # Not touching (distance 50, sum of radii 20)
        self.obj4 = GameObject(Vector2(5, 0), radius=10)   # Overlapping (distance 5, sum of radii 20)
    
    def test_check_circle_collision_touching(self):
        """Test collision detection for objects that are just touching."""
        # Objects with centers 15 units apart and radius 10 each should just touch
        collision = CollisionDetector.check_circle_collision(self.obj1, self.obj2)
        self.assertTrue(collision)
    
    def test_check_circle_collision_overlapping(self):
        """Test collision detection for overlapping objects."""
        collision = CollisionDetector.check_circle_collision(self.obj1, self.obj4)
        self.assertTrue(collision)
    
    def test_check_circle_collision_not_touching(self):
        """Test collision detection for objects that are not touching."""
        collision = CollisionDetector.check_circle_collision(self.obj1, self.obj3)
        self.assertFalse(collision)
    
    def test_check_circle_collision_inactive_objects(self):
        """Test that inactive objects don't collide."""
        self.obj1.active = False
        collision = CollisionDetector.check_circle_collision(self.obj1, self.obj4)
        self.assertFalse(collision)
        
        self.obj1.active = True
        self.obj4.active = False
        collision = CollisionDetector.check_circle_collision(self.obj1, self.obj4)
        self.assertFalse(collision)
    
    def test_check_circle_collision_with_distance(self):
        """Test collision detection that also returns distance."""
        collision, distance = CollisionDetector.check_circle_collision_with_distance(self.obj1, self.obj2)
        
        self.assertTrue(collision)
        self.assertEqual(distance, 20.0)
        
        collision, distance = CollisionDetector.check_circle_collision_with_distance(self.obj1, self.obj3)
        self.assertFalse(collision)
        self.assertEqual(distance, 50.0)
    
    def test_check_circle_collision_with_distance_inactive(self):
        """Test collision with distance for inactive objects."""
        self.obj1.active = False
        collision, distance = CollisionDetector.check_circle_collision_with_distance(self.obj1, self.obj2)
        
        self.assertFalse(collision)
        self.assertEqual(distance, float('inf'))
    
    def test_get_collision_objects(self):
        """Test getting all objects colliding with a target."""
        objects = [self.obj2, self.obj3, self.obj4]  # obj2 touching, obj3 not, obj4 overlapping
        
        colliding = CollisionDetector.get_collision_objects(objects, self.obj1)
        
        self.assertEqual(len(colliding), 2)
        self.assertIn(self.obj2, colliding)
        self.assertIn(self.obj4, colliding)
        self.assertNotIn(self.obj3, colliding)
    
    def test_get_collision_objects_excludes_self(self):
        """Test that get_collision_objects excludes the target object itself."""
        objects = [self.obj1, self.obj2, self.obj3]
        
        colliding = CollisionDetector.get_collision_objects(objects, self.obj1)
        
        self.assertNotIn(self.obj1, colliding)
    
    def test_get_all_collisions(self):
        """Test getting all collision pairs from a list."""
        objects = [self.obj1, self.obj2, self.obj3, self.obj4]
        
        collisions = CollisionDetector.get_all_collisions(objects)
        
        # Expected collisions: (obj1, obj2), (obj1, obj4), (obj2, obj4)
        self.assertEqual(len(collisions), 3)
        
        collision_pairs = set()
        for pair in collisions:
            # Sort pair to handle order independence
            sorted_pair = tuple(sorted([pair[0], pair[1]], key=lambda x: id(x)))
            collision_pairs.add(sorted_pair)
        
        expected_pair1 = tuple(sorted([self.obj1, self.obj2], key=lambda x: id(x)))
        expected_pair2 = tuple(sorted([self.obj1, self.obj4], key=lambda x: id(x)))
        expected_pair3 = tuple(sorted([self.obj2, self.obj4], key=lambda x: id(x)))
        
        self.assertIn(expected_pair1, collision_pairs)
        self.assertIn(expected_pair2, collision_pairs)
        self.assertIn(expected_pair3, collision_pairs)
    
    def test_find_closest_object(self):
        """Test finding the closest object to a target."""
        objects = [self.obj2, self.obj3, self.obj4]
        
        closest = CollisionDetector.find_closest_object(objects, self.obj1)
        
        # obj4 is at distance 5, obj2 at distance 20, obj3 at distance 50
        self.assertEqual(closest, self.obj4)
    
    def test_find_closest_object_empty_list(self):
        """Test finding closest object with empty list."""
        closest = CollisionDetector.find_closest_object([], self.obj1)
        self.assertIsNone(closest)
    
    def test_find_closest_object_excludes_self(self):
        """Test that find_closest_object excludes the target itself."""
        objects = [self.obj1, self.obj2, self.obj3]
        
        closest = CollisionDetector.find_closest_object(objects, self.obj1)
        
        self.assertNotEqual(closest, self.obj1)
        self.assertEqual(closest, self.obj2)
    
    def test_find_closest_object_excludes_inactive(self):
        """Test that find_closest_object excludes inactive objects."""
        self.obj4.active = False  # obj4 would be closest but is inactive
        objects = [self.obj2, self.obj3, self.obj4]
        
        closest = CollisionDetector.find_closest_object(objects, self.obj1)
        
        self.assertEqual(closest, self.obj2)  # Should be obj2, not the inactive obj4
    
    def test_objects_within_range(self):
        """Test getting objects within a specified range."""
        objects = [self.obj2, self.obj3, self.obj4]
        
        # Range of 20 should include obj2 (distance 20) and obj4 (distance 5)
        within_range = CollisionDetector.objects_within_range(objects, self.obj1, 20.0)
        
        self.assertEqual(len(within_range), 2)
        self.assertIn(self.obj2, within_range)
        self.assertIn(self.obj4, within_range)
        self.assertNotIn(self.obj3, within_range)
        
        # Should be sorted by distance (obj4 first, then obj2)
        self.assertEqual(within_range[0], self.obj4)
        self.assertEqual(within_range[1], self.obj2)
    
    def test_objects_within_range_excludes_self(self):
        """Test that objects_within_range excludes the target object."""
        objects = [self.obj1, self.obj2, self.obj3]
        
        within_range = CollisionDetector.objects_within_range(objects, self.obj1, 100.0)
        
        self.assertNotIn(self.obj1, within_range)
    
    def test_objects_within_range_excludes_inactive(self):
        """Test that objects_within_range excludes inactive objects."""
        self.obj4.active = False
        objects = [self.obj2, self.obj3, self.obj4]
        
        within_range = CollisionDetector.objects_within_range(objects, self.obj1, 20.0)
        
        self.assertEqual(len(within_range), 1)
        self.assertEqual(within_range[0], self.obj2)
        self.assertNotIn(self.obj4, within_range)
    
    def test_edge_case_same_position(self):
        """Test collision detection for objects at the same position."""
        obj_same_pos = GameObject(Vector2(0, 0), radius=5)
        
        collision = CollisionDetector.check_circle_collision(self.obj1, obj_same_pos)
        self.assertTrue(collision)
    
    def test_edge_case_zero_radius(self):
        """Test collision detection with zero radius objects."""
        obj_zero = GameObject(Vector2(0, 0), radius=0)
        obj_small = GameObject(Vector2(5, 0), radius=0)
        
        collision = CollisionDetector.check_circle_collision(obj_zero, obj_small)
        self.assertFalse(collision)
        
        # Zero radius object touching non-zero radius
        collision = CollisionDetector.check_circle_collision(obj_zero, self.obj1)
        self.assertTrue(collision)  # Distance 0 < radius 10


if __name__ == '__main__':
    unittest.main()