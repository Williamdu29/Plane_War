# Game constants

SCREEN_WIDTH = 480
SCREEN_HEIGHT = 800
FPS = 60

# Player settings
PLAYER_SPEED = 6
PLAYER_MAX_HP = 100
PLAYER_DAMAGE = 20
PLAYER_SHOOT_COOLDOWN = 250  # ms
PLAYER_INVINCIBLE_TIME = 1500  # ms of invincibility after hit

# Bullet settings
BULLET_SPEED = 10
BULLET_WIDTH = 4
BULLET_HEIGHT = 16

# Enemy settings
ENEMY_SPAWN_INTERVAL_INITIAL = 1200  # ms, initial spawn interval
ENEMY_SPAWN_INTERVAL_MIN = 400       # ms, minimum spawn interval
ENEMY_SPEED_MIN = 2
ENEMY_SPEED_MAX = 5
ENEMY_SCORE = 10

# Starfield settings
STAR_LAYERS = 3
STARS_PER_LAYER = 60

# Explosion settings
EXPLOSION_PARTICLES = 30
EXPLOSION_LIFETIME = 40  # frames

# Boss settings
BOSS_HP = 50
BOSS_DAMAGE_PER_HIT = 10
BOSS_SPAWN_INTERVAL_MIN = 15000  # ms (15 seconds)
BOSS_SPAWN_INTERVAL_MAX = 25000  # ms (25 seconds)
BOSS_SPEED_Y = 1.5               # entry descent speed
BOSS_SPEED_X = 2.0               # horizontal movement speed
BOSS_SHOOT_COOLDOWN = 800        # boss shoot cooldown (ms)
BOSS_MAX_COUNT = 2               # max simultaneous bosses
BOSS_SCORE = 100                 # boss kill score
BOSS_ENTER_Y = 100               # Y position where boss stops descending

# Enemy bullet settings
ENEMY_BULLET_SPEED = 5           # boss bullet downward speed
ENEMY_BULLET_DAMAGE = 15         # boss bullet damage to player

# Trail particle settings
TRAIL_LIFETIME = 20              # trail particle lifetime in frames
TRAIL_SPAWN_INTERVAL = 3         # frames between trail spawns
TRAIL_MAX_COUNT = 60             # max trail particles

# Nebula settings
NEBULA_BLOBS = 20                # nebula blob count
NEBULA_SPEED_MIN = 0.05
NEBULA_SPEED_MAX = 0.15
COLORED_STARS_COUNT = 20         # colored giant stars

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
YELLOW = (255, 255, 50)
ORANGE = (255, 165, 0)
BLUE = (50, 100, 255)
CYAN = (0, 200, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (40, 40, 40)
