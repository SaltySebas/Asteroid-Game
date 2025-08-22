from typing import List, Tuple, Optional
from objects.game_object import GameObject


class CollisionDetector:
    """Utility class for handling collision detection between game objects."""
    
    @staticmethod
    def check_circle_collision(obj1: GameObject, obj2: GameObject) -> bool:
        """
        Check if two circular objects are colliding.
        
        Args:
            obj1 (GameObject): First object
            obj2 (GameObject): Second object
            
        Returns:
            bool: True if objects are colliding, False otherwise
        """
        if not (obj1.is_active() and obj2.is_active()):
            return False
        
        # Calculate distance between centers
        distance = obj1.position.distance_to(obj2.position)
        
        # Check if distance is less than or equal to sum of radii
        return distance <= (obj1.radius + obj2.radius)
    
    @staticmethod
    def check_circle_collision_with_distance(obj1: GameObject, obj2: GameObject) -> Tuple[bool, float]:
        """
        Check collision and return both result and distance.
        
        Args:
            obj1 (GameObject): First object
            obj2 (GameObject): Second object
            
        Returns:
            Tuple[bool, float]: (collision_detected, distance_between_centers)
        """
        if not (obj1.is_active() and obj2.is_active()):
            return False, float('inf')
        
        distance = obj1.position.distance_to(obj2.position)
        collision = distance <= (obj1.radius + obj2.radius)
        
        return collision, distance
    
    @staticmethod
    def get_collision_objects(objects: List[GameObject], target: GameObject) -> List[GameObject]:
        """
        Get all objects from a list that are colliding with the target object.
        
        Args:
            objects (List[GameObject]): List of objects to check
            target (GameObject): Target object to check collisions against
            
        Returns:
            List[GameObject]: List of objects colliding with target
        """
        colliding_objects = []
        
        for obj in objects:
            if obj is target:  # Don't check collision with self
                continue
            
            if CollisionDetector.check_circle_collision(obj, target):
                colliding_objects.append(obj)
        
        return colliding_objects
    
    @staticmethod
    def get_all_collisions(objects: List[GameObject]) -> List[Tuple[GameObject, GameObject]]:
        """
        Get all collision pairs from a list of objects.
        
        Args:
            objects (List[GameObject]): List of objects to check
            
        Returns:
            List[Tuple[GameObject, GameObject]]: List of collision pairs
        """
        collisions = []
        
        for i in range(len(objects)):
            for j in range(i + 1, len(objects)):
                obj1, obj2 = objects[i], objects[j]
                
                if CollisionDetector.check_circle_collision(obj1, obj2):
                    collisions.append((obj1, obj2))
        
        return collisions
    
    @staticmethod
    def find_closest_object(objects: List[GameObject], target: GameObject) -> Optional[GameObject]:
        """
        Find the closest object to the target from a list of objects.
        
        Args:
            objects (List[GameObject]): List of objects to search
            target (GameObject): Target object
            
        Returns:
            Optional[GameObject]: Closest object, or None if list is empty
        """
        if not objects:
            return None
        
        closest_obj = None
        closest_distance = float('inf')
        
        for obj in objects:
            if obj is target or not obj.is_active():
                continue
            
            distance = target.distance_to(obj)
            if distance < closest_distance:
                closest_distance = distance
                closest_obj = obj
        
        return closest_obj
    
    @staticmethod
    def objects_within_range(objects: List[GameObject], target: GameObject, max_range: float) -> List[GameObject]:
        """
        Get all objects within a specified range of the target.
        
        Args:
            objects (List[GameObject]): List of objects to check
            target (GameObject): Target object
            max_range (float): Maximum distance to include objects
            
        Returns:
            List[GameObject]: Objects within range, sorted by distance
        """
        objects_in_range = []
        
        for obj in objects:
            if obj is target or not obj.is_active():
                continue
            
            distance = target.distance_to(obj)
            if distance <= max_range:
                objects_in_range.append((obj, distance))
        
        # Sort by distance and return just the objects
        objects_in_range.sort(key=lambda x: x[1])
        return [obj for obj, _ in objects_in_range]