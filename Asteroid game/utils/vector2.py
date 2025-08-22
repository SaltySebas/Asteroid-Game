import math


class Vector2:
    """2D vector class for position, velocity, and direction calculations."""
    
    def __init__(self, x=0.0, y=0.0):
        self.x = float(x)
        self.y = float(y)
    
    def __repr__(self):
        return f"Vector2({self.x}, {self.y})"
    
    def __eq__(self, other):
        if not isinstance(other, Vector2):
            return False
        return abs(self.x - other.x) < 1e-10 and abs(self.y - other.y) < 1e-10
    
    def __add__(self, other):
        return Vector2(self.x + other.x, self.y + other.y)
    
    def __sub__(self, other):
        return Vector2(self.x - other.x, self.y - other.y)
    
    def __mul__(self, scalar):
        return Vector2(self.x * scalar, self.y * scalar)
    
    def __rmul__(self, scalar):
        return self.__mul__(scalar)
    
    def __truediv__(self, scalar):
        if scalar == 0:
            raise ValueError("Cannot divide vector by zero")
        return Vector2(self.x / scalar, self.y / scalar)
    
    def magnitude(self):
        """Calculate the magnitude (length) of the vector."""
        return math.sqrt(self.x * self.x + self.y * self.y)
    
    def magnitude_squared(self):
        """Calculate the squared magnitude (more efficient when comparing distances)."""
        return self.x * self.x + self.y * self.y
    
    def normalize(self):
        """Return a normalized (unit) vector in the same direction."""
        mag = self.magnitude()
        if mag == 0:
            return Vector2(0, 0)
        return Vector2(self.x / mag, self.y / mag)
    
    def normalize_in_place(self):
        """Normalize this vector in place."""
        mag = self.magnitude()
        if mag != 0:
            self.x /= mag
            self.y /= mag
    
    def rotate(self, angle_degrees):
        """Return a new vector rotated by the given angle in degrees."""
        angle_rad = math.radians(angle_degrees)
        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)
        
        new_x = self.x * cos_a - self.y * sin_a
        new_y = self.x * sin_a + self.y * cos_a
        
        return Vector2(new_x, new_y)
    
    def rotate_in_place(self, angle_degrees):
        """Rotate this vector in place by the given angle in degrees."""
        angle_rad = math.radians(angle_degrees)
        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)
        
        new_x = self.x * cos_a - self.y * sin_a
        new_y = self.x * sin_a + self.y * cos_a
        
        self.x = new_x
        self.y = new_y
    
    def distance_to(self, other):
        """Calculate the distance to another vector."""
        dx = self.x - other.x
        dy = self.y - other.y
        return math.sqrt(dx * dx + dy * dy)
    
    def distance_squared_to(self, other):
        """Calculate the squared distance to another vector (more efficient)."""
        dx = self.x - other.x
        dy = self.y - other.y
        return dx * dx + dy * dy
    
    def dot(self, other):
        """Calculate the dot product with another vector."""
        return self.x * other.x + self.y * other.y
    
    def cross(self, other):
        """Calculate the 2D cross product (returns scalar)."""
        return self.x * other.y - self.y * other.x
    
    def angle_to(self, other):
        """Calculate the angle to another vector in degrees."""
        dot_product = self.dot(other)
        mag_product = self.magnitude() * other.magnitude()
        
        if mag_product == 0:
            return 0
        
        cos_angle = dot_product / mag_product
        # Clamp to avoid floating point errors
        cos_angle = max(-1, min(1, cos_angle))
        
        return math.degrees(math.acos(cos_angle))
    
    def copy(self):
        """Return a copy of this vector."""
        return Vector2(self.x, self.y)
    
    @staticmethod
    def from_angle(angle_degrees, magnitude=1.0):
        """Create a vector from an angle in degrees and magnitude."""
        angle_rad = math.radians(angle_degrees)
        return Vector2(
            math.cos(angle_rad) * magnitude,
            math.sin(angle_rad) * magnitude
        )
    
    @staticmethod
    def zero():
        """Return a zero vector."""
        return Vector2(0, 0)
    
    @staticmethod
    def up():
        """Return an up vector (0, -1) - negative Y is up in screen coordinates."""
        return Vector2(0, -1)
    
    @staticmethod
    def down():
        """Return a down vector (0, 1)."""
        return Vector2(0, 1)
    
    @staticmethod
    def left():
        """Return a left vector (-1, 0)."""
        return Vector2(-1, 0)
    
    @staticmethod
    def right():
        """Return a right vector (1, 0)."""
        return Vector2(1, 0)