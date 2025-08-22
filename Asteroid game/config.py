# Game configuration constants

# Screen settings - FULL HD
SCREEN_WIDTH = 1920  # Full HD width (was 800)
SCREEN_HEIGHT = 1080  # Full HD height (was 600)
FPS = 60

# Colors (RGB)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

# Physics settings
FRICTION = 0.98
MAX_VELOCITY = 35.0  # 350% faster: 10.0 * 3.5 = 35.0

# Spaceship settings
SPACESHIP_SIZE = 12  # Increased from 8 to make spaceship bigger
SPACESHIP_THRUST_POWER = 1.05  # 350% faster: 0.3 * 3.5 = 1.05
SPACESHIP_ROTATION_SPEED = 17.5  # 350% faster: 5.0 * 3.5 = 17.5

# Projectile settings
PROJECTILE_SPEED = 50.0  # 500% faster: 10.0 * 5.0 = 50.0
PROJECTILE_LIFETIME = 100.0  # 2000% further: 5.0 * 20 = 100.0 seconds
PROJECTILE_SIZE = 2
MAX_PROJECTILES = 10
FIRING_COOLDOWN = 0.30  # Half fire rate: 0.15 * 2 = 0.30 seconds between shots

# Asteroid settings - 10X FASTER
LARGE_ASTEROID_SIZE = 40
MEDIUM_ASTEROID_SIZE = 25
SMALL_ASTEROID_SIZE = 15
MAX_ASTEROIDS = 40  # Double for larger screen (was 20)
ASTEROID_MIN_SPEED = 10.0  # 10x faster: original was 1.0
ASTEROID_MAX_SPEED = 30.0  # 10x faster: original was 3.0

# Scoring
LARGE_ASTEROID_POINTS = 20
MEDIUM_ASTEROID_POINTS = 50
SMALL_ASTEROID_POINTS = 100

# Game settings
STARTING_LIVES = 3
STARTING_ASTEROIDS = 8  # Double for larger screen (was 4)