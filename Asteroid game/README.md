# Python Asteroids Game

A classic 2D space shooter game built in Python using pygame. Navigate your spaceship through space, destroying asteroids that break into smaller fragments while avoiding collisions.

## Features

- **Full HD Ultra-Speed Gameplay**: 1920x1080 resolution with extreme speeds
- **Lightning-Fast Asteroids**: Asteroids move 10x faster for intense action
- **Progressive Difficulty**: Each wave spawns more asteroids as you advance
- **Extreme Physics**: Ultra-fast momentum-based controls (350% speed increase)
- **Long-Range Combat**: Projectiles travel 2000% farther with 500% speed increase
- **Asteroid Fragmentation**: Large asteroids break into medium, medium into small
- **Visual Effects**: Explosion particles, thrust effects, and screen shake
- **Scoring System**: Points awarded based on asteroid size (20/50/100 points)
- **Lives System**: Start with 3 lives, lose one when colliding with asteroids
- **Wave Progression**: Complete waves to advance with bonus points
- **High Score Tracking**: Keep track of your best performance

## Requirements

- Python 3.7+
- pygame 2.0.0+
- Display capable of 1920x1080 resolution (Full HD)

## Installation

1. Clone or download this repository
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## How to Play

1. Run the game:
   ```bash
   python main.py
   ```

2. **Controls** (supports both WASD and Arrow Keys):
   - **W** or **↑** - High-speed thrust forward
   - **A** or **←** - Fast rotate left
   - **D** or **→** - Fast rotate right
   - **SPACE** or **CTRL** - Fire long-range projectiles (slower rate)
   - **P** - Pause/unpause game
   - **ESC** - Quit game or return to menu
   - **R** - Reset to main menu

3. **Objective**:
   - Destroy all asteroids to complete a wave
   - Avoid colliding with asteroids
   - Survive as long as possible and achieve a high score

## Game Mechanics

### Asteroids
- **Large Asteroids**: 40px radius, 20 points, break into 2-3 medium asteroids
- **Medium Asteroids**: 25px radius, 50 points, break into 2-3 small asteroids  
- **Small Asteroids**: 15px radius, 100 points, destroyed completely

### Spaceship
- **Movement**: High-speed momentum-based physics (350% faster than standard)
- **Size**: Larger, more visible spaceship for better gameplay
- **Firing**: Long-range projectiles with 100-second lifetime and reduced fire rate
- **Lives**: Start with 3 lives, 2-second invulnerability after collision
- **Screen Wrapping**: Spaceship wraps around screen edges

### Scoring
- Points for destroying asteroids based on size
- Wave completion bonus (wave number × 100 points)
- Accuracy tracking (asteroids destroyed / shots fired)

## Project Structure

```
/
├── main.py                 # Main game loop and pygame integration
├── game_manager.py         # Game state and logic management
├── effects.py             # Visual effects system
├── config.py              # Game configuration constants
├── requirements.txt       # Python dependencies
├── objects/               # Game object classes
│   ├── game_object.py     # Base GameObject class
│   ├── spaceship.py       # Player spaceship
│   ├── asteroid.py        # Asteroid objects and field management
│   └── projectile.py      # Projectile objects and management
├── utils/                 # Utility classes
│   ├── vector2.py         # 2D vector mathematics
│   └── collision.py       # Collision detection utilities
└── tests/                 # Unit and integration tests
    ├── test_*.py          # Individual component tests
    └── test_integration.py # Full game integration tests
```

## Development

### Running Tests

Run the test suite to verify game functionality:

```bash
# Run all tests
python -m pytest tests/

# Run specific test file
python -m pytest tests/test_spaceship.py -v

# Run integration tests
python -m pytest tests/test_integration.py -v
```

### Code Organization

The game follows a component-based architecture:

- **GameManager**: Central coordinator for game state, scoring, and object interactions
- **GameObject**: Base class for all game entities with position, velocity, and collision
- **Specialized Objects**: Spaceship, Asteroid, and Projectile classes with specific behaviors
- **Effects System**: Particle effects, explosions, and visual enhancements
- **Collision Detection**: Efficient circular collision detection with spatial optimization

### Performance

The game is optimized for 60 FPS gameplay with:
- Object pooling for frequently created/destroyed entities
- Efficient collision detection algorithms
- Limited particle counts for visual effects
- Frame-rate independent physics calculations

## Technical Details

- **Language**: Python 3.7+
- **Framework**: pygame 2.0.0+
- **Architecture**: Component-based entity system
- **Physics**: Euler integration with circular collision detection
- **Graphics**: 2D vector graphics with particle effects
- **Input**: Real-time keyboard input processing
- **Testing**: Comprehensive unit and integration test suite

## License

This project is open source and available under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

## Acknowledgments

Inspired by the classic Asteroids arcade game by Atari (1979). Built as a demonstration of game development principles using Python and pygame.