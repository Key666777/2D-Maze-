import pygame
import sys
import time
import os
import random
import math
from typing import Tuple, Optional, Dict, List
from enum import Enum

from game_state import GameState


class Theme(Enum):
    """Game themes with different visual styles."""
    GALAXY = "galaxy"
    LAVA_ZONE = "lava_zone"
    ICE_LAB = "ice_lab"
    TECH = "tech"
    NATURE = "nature"


class PowerUpType(Enum):
    """Types of power-ups available in the game."""
    SHIELD = "shield"
    TELEPORT = "teleport"
    SLOWMO = "slowmo"
    MAGNET = "magnet"


class EnemyType(Enum):
    """Types of enemies with different behaviors."""
    CHASER_BOT = "chaser_bot"
    SNIPER_BOT = "sniper_bot"
    KAMIKAZE_BOT = "kamikaze_bot"


class PowerUp:
    """Represents a power-up in the game."""

    def __init__(self, power_type: PowerUpType, x: int, y: int):
        self.power_type = power_type
        self.x = x
        self.y = y
        self.active = True
        self.duration = 0
        self.max_duration = 0

    def get_position(self) -> Tuple[int, int]:
        return (self.y, self.x)  # Return as (row, col)

    def get_grid_char(self) -> str:
        """Get the character representation for the grid."""
        char_map = {
            PowerUpType.SHIELD: "S",
            PowerUpType.TELEPORT: "T",
            PowerUpType.SLOWMO: "M",
            PowerUpType.MAGNET: "G"
        }
        return char_map.get(self.power_type, "?")


class MovingObstacle:
    """Represents a moving obstacle that changes state over time."""

    def __init__(self, x: int, y: int, switch_interval: float = 1.0):
        self.x = x
        self.y = y
        self.switch_interval = switch_interval
        self.last_switch = time.time()
        self.is_wall = False  # False = walkable, True = wall

    def update(self):
        """Update obstacle state based on timer."""
        current_time = time.time()
        if current_time - self.last_switch >= self.switch_interval:
            self.is_wall = not self.is_wall
            self.last_switch = current_time

    def get_position(self) -> Tuple[int, int]:
        return (self.y, self.x)  # Return as (row, col)

    def get_grid_char(self) -> str:
        """Get the character representation for the grid."""
        return "#" if self.is_wall else "."


class LargeMazeGame:
    """
    Enhanced 2D maze game with level progression, themes, power-ups, and more.
    """

    def __init__(self, width: int = 800, height: int = 600, base_cell_size: int = 60):
        pygame.init()
        self.width = width
        self.height = height
        self.base_cell_size = base_cell_size  # Base cell size for level 1
        # Current cell size (will be calculated dynamically)
        self.cell_size = base_cell_size
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("2D Maze Game - Enhanced with Level System")

        # Level system - infinite progression
        self.current_level = 1
        self.level_complete = False
        self.level_transition_timer = 0
        self.transition_duration = 2.0  # seconds

        # Theme system
        self.current_theme = Theme.GALAXY
        self.theme_landmarks = []

        # Power-up system
        self.power_ups = []
        self.active_power_ups = {}  # type -> remaining duration
        self.shield_active = False
        self.slowmo_active = False
        self.magnet_active = False

        # Weapon system attributes
        self.has_shield = False
        self.weapon_type = "none"  # could be "gun_bullet" or "gun_wall"
        self.shield_timer = 0
        self.weapon_timer = 0
        self.weapon_boxes = []
        self.last_weapon_message = ""
        self.weapon_message_timer = 0.0

        # Player bullet system
        self.player_bullets = []
        self.last_player_shot = 0
        self.player_shot_cooldown = 0.3  # seconds between shots

        # Enemy variants
        self.enemy_variants = []

        # Moving obstacles
        self.moving_obstacles = []

        # Calculate grid size based on level
        self.grid_size = self._calculate_grid_size()
        self.game_state = GameState(self.grid_size, self.current_level)

        # Image assets
        self.sprites = {}
        self.background = None
        self.grid_background = None
        self.power_up_sprites = {}

        # Calculate cell size and grid position
        self._update_cell_size_and_grid_position()

        # Load assets after cell size is calculated
        self.load_assets()

        # Colors for different themes
        self.theme_colors = {
            Theme.GALAXY: {
                "background": (10, 10, 30),
                "wall": (100, 100, 200),
                "player": (0, 255, 255),
                "enemy": (255, 100, 100),
                "weapon": (255, 255, 0),
                "exit": (0, 255, 0),
                "empty": (20, 20, 50),
                "landmark": (255, 165, 0),
                "text": (255, 255, 255),
                "ui_bg": (30, 30, 60)
            },
            Theme.LAVA_ZONE: {
                "background": (40, 10, 10),
                "wall": (150, 50, 50),
                "player": (255, 200, 0),
                "enemy": (255, 50, 50),
                "weapon": (255, 255, 0),
                "exit": (0, 255, 0),
                "empty": (60, 20, 20),
                "landmark": (255, 100, 0),
                "text": (255, 255, 255),
                "ui_bg": (60, 20, 20)
            },
            Theme.ICE_LAB: {
                "background": (10, 20, 40),
                "wall": (150, 200, 255),
                "player": (0, 255, 255),
                "enemy": (255, 100, 150),
                "weapon": (255, 255, 0),
                "exit": (0, 255, 0),
                "empty": (20, 40, 60),
                "landmark": (200, 255, 255),
                "text": (255, 255, 255),
                "ui_bg": (30, 50, 70)
            },
            Theme.TECH: {
                "background": (20, 20, 20),
                "wall": (100, 100, 100),
                "player": (0, 255, 0),
                "enemy": (255, 0, 0),
                "weapon": (255, 255, 0),
                "exit": (0, 255, 255),
                "empty": (50, 50, 50),
                "landmark": (255, 165, 0),
                "text": (255, 255, 255),
                "ui_bg": (40, 40, 40)
            },
            Theme.NATURE: {
                "background": (20, 40, 20),
                "wall": (100, 150, 100),
                "player": (0, 255, 0),
                "enemy": (255, 100, 100),
                "weapon": (255, 255, 0),
                "exit": (0, 255, 0),
                "empty": (40, 60, 40),
                "landmark": (255, 200, 0),
                "text": (255, 255, 255),
                "ui_bg": (50, 70, 50)
            }
        }

        # Game settings
        self.show_path = False
        self.use_images = True

        # Bullet system timing
        self.last_bullet_update = time.time()
        self.bullet_update_interval = 0.1

        # Fonts
        self.font = pygame.font.Font(None, 20)
        self.small_font = pygame.font.Font(None, 16)
        self.large_font = pygame.font.Font(None, 36)

        # Initialize first level
        self._initialize_level()

    def _calculate_grid_size(self) -> Tuple[int, int]:
        """Calculate grid size based on current level with reasonable limits."""
        base_size = 9
        size_increase = (self.current_level - 1) * 2
        grid_size = base_size + size_increase

        # Cap at reasonable maximum to prevent performance issues
        max_size = 25
        grid_size = min(grid_size, max_size)

        return (grid_size, grid_size)

    def _update_cell_size_and_grid_position(self):
        """Calculate cell size and grid position - use consistent sizing approach."""
        # Use a consistent cell size based on the base size
        # For larger grids, scale down proportionally but maintain minimum size
        # 18 = 9+9 for level 1
        grid_size_factor = max(
            1, (self.game_state.rows + self.game_state.cols) / 18)

        # Calculate cell size with reasonable bounds
        self.cell_size = max(
            25, min(60, int(self.base_cell_size / grid_size_factor)))

        # Calculate grid dimensions and position
        self.grid_width = self.game_state.cols * self.cell_size
        self.grid_height = self.game_state.rows * self.cell_size

        # Ensure grid fits within window bounds
        available_width = self.width - 40
        available_height = self.height - 40

        if self.grid_width > available_width:
            self.cell_size = available_width // self.game_state.cols
            self.grid_width = self.game_state.cols * self.cell_size
            self.grid_height = self.game_state.rows * self.cell_size

        if self.grid_height > available_height:
            self.cell_size = available_height // self.game_state.rows
            self.grid_width = self.game_state.cols * self.cell_size
            self.grid_height = self.game_state.rows * self.cell_size

        # Ensure minimum cell size
        self.cell_size = max(self.cell_size, 20)

        self.grid_x = 20  # Fixed left padding
        # Center vertically
        self.grid_y = (self.height - self.grid_height) // 2

        # Only reload sprites if cell size actually changed
        if not hasattr(self, '_last_cell_size') or self._last_cell_size != self.cell_size:
            self._reload_sprites_for_cell_size()
            self._last_cell_size = self.cell_size

    def _reload_sprites_for_cell_size(self):
        """Reload and rescale sprites for the current cell size."""
        assets_dir = "assets"

        # Reload main sprites
        sprite_files = {
            "player": "finalplayer.png",
            "enemy": "Ulenemy.png",
            "weapon": "Ulweapon.png",
            "exit": "Exit Sign-1.png",
            "wall": "Ulwall.png",
            "bullet": "bullet.png"
        }

        for sprite_name, filename in sprite_files.items():
            filepath = os.path.join(assets_dir, filename)
            if os.path.exists(filepath):
                try:
                    image = pygame.image.load(filepath)
                    scaled_image = pygame.transform.scale(
                        image, (self.cell_size, self.cell_size)
                    )
                    self.sprites[sprite_name] = scaled_image
                except pygame.error:
                    self.sprites[sprite_name] = None

        # Reload power-up sprites
        power_up_files = {
            PowerUpType.SHIELD: "shield.png",
            PowerUpType.TELEPORT: "teleport.png",
            PowerUpType.SLOWMO: "slowmo.png",
            PowerUpType.MAGNET: "magnet.png"
        }

        for power_type, filename in power_up_files.items():
            filepath = os.path.join(assets_dir, filename)
            if os.path.exists(filepath):
                try:
                    image = pygame.image.load(filepath)
                    scaled_image = pygame.transform.scale(
                        image, (self.cell_size, self.cell_size)
                    )
                    self.power_up_sprites[power_type] = scaled_image
                except pygame.error:
                    self.power_up_sprites[power_type] = None

    def _initialize_level(self):
        """Initialize a new level with all features."""
        # Update grid size for new level
        self.grid_size = self._calculate_grid_size()
        self.game_state = GameState(self.grid_size, self.current_level)

        # Update cell size and grid position - only once per level
        self._update_cell_size_and_grid_position()

        # Theme changes every 5 levels for visual variety
        theme_index = (self.current_level - 1) // 5
        available_themes = list(Theme)
        self.current_theme = available_themes[theme_index % len(
            available_themes)]

        # Generate theme landmarks
        self._generate_theme_landmarks()

        # Generate power-ups
        self._generate_power_ups()

        # Generate weapon boxes
        self._generate_weapon_boxes()

        # Generate enemy variants
        self._generate_enemy_variants()

        # Generate moving obstacles
        self._generate_moving_obstacles()

        # Reset power-up states
        self.active_power_ups = {}
        self.shield_active = False
        self.slowmo_active = False
        self.magnet_active = False

        # Update grid background scaling for new level
        if hasattr(self, 'grid_background') and self.grid_background is not None:
            # Create a fresh scaled version for the new grid size
            grid_bg_path = os.path.join("assets", "final_background.png")
            if os.path.exists(grid_bg_path):
                try:
                    original_bg = pygame.image.load(grid_bg_path)
                    self.grid_background = pygame.transform.scale(
                        original_bg, (self.grid_width, self.grid_height)
                    )
                except pygame.error:
                    # If loading fails, set to None
                    self.grid_background = None
        else:
            # Load grid background if it doesn't exist yet
            grid_bg_path = os.path.join("assets", "final_background.png")
            if os.path.exists(grid_bg_path):
                try:
                    self.grid_background = pygame.image.load(grid_bg_path)
                    self.grid_background = pygame.transform.scale(
                        self.grid_background, (self.grid_width,
                                               self.grid_height)
                    )
                except pygame.error:
                    self.grid_background = None

        print(
            f"Initialized Level {self.current_level} with {self.grid_size[0]}x{self.grid_size[1]} grid")
        print(f"Theme: {self.current_theme.value}")

    def _generate_theme_landmarks(self):
        """Generate theme-specific landmarks."""
        self.theme_landmarks = []
        num_landmarks = random.randint(2, 4)

        for _ in range(num_landmarks):
            attempts = 0
            while attempts < 50:
                r = random.randint(1, self.game_state.rows - 2)
                c = random.randint(1, self.game_state.cols - 2)

                if self.game_state.grid[r][c] == ".":
                    self.game_state.grid[r][c] = "L"
                    self.theme_landmarks.append((r, c))
                    break
                attempts += 1

    def _generate_power_ups(self):
        """Generate power-ups for the current level with level-based scaling."""
        self.power_ups = []

        # Start power-ups from level 5
        if self.current_level < 5:
            return

        # Scale power-up count with level
        base_power_ups = 1
        # Add 1 every 3 levels after level 5
        power_up_scaling = max(0, (self.current_level - 5) // 3)
        num_power_ups = base_power_ups + power_up_scaling

        # Cap at reasonable maximum
        max_power_ups = min(
            4, (self.game_state.rows + self.game_state.cols) // 8)
        num_power_ups = min(num_power_ups, max_power_ups)

        power_up_types = list(PowerUpType)

        for _ in range(num_power_ups):
            power_type = random.choice(power_up_types)
            attempts = 0

            while attempts < 50:
                r = random.randint(1, self.game_state.rows - 2)
                c = random.randint(1, self.game_state.cols - 2)

                if self.game_state.grid[r][c] == ".":
                    power_up = PowerUp(power_type, c, r)
                    self.power_ups.append(power_up)
                    self.game_state.grid[r][c] = power_up.get_grid_char()
                    break
                attempts += 1

    def _generate_weapon_boxes(self):
        """Generate weapon boxes for the current level."""
        self.weapon_boxes = []

        # Start weapon boxes from level 10
        if self.current_level < 10:
            return

        # Scale weapon box count with level
        base_weapon_boxes = 1
        # Add 1 every 5 levels after level 10
        weapon_box_scaling = max(0, (self.current_level - 10) // 5)
        num_weapon_boxes = base_weapon_boxes + weapon_box_scaling

        # Cap at reasonable maximum
        max_weapon_boxes = min(
            3, (self.game_state.rows + self.game_state.cols) // 10)
        num_weapon_boxes = min(num_weapon_boxes, max_weapon_boxes)

        weapon_box_types = ["gun_bullet", "gun_wall"]

        for _ in range(num_weapon_boxes):
            weapon_type = random.choice(weapon_box_types)
            attempts = 0

            while attempts < 50:
                r = random.randint(1, self.game_state.rows - 2)
                c = random.randint(1, self.game_state.cols - 2)

                if self.game_state.grid[r][c] == ".":
                    weapon_box = {
                        "type": weapon_type,
                        "position": (r, c),
                        "last_collected": time.time()
                    }
                    self.weapon_boxes.append(weapon_box)
                    self.game_state.grid[r][c] = "W"
                    break
                attempts += 1

    def apply_weapon_power_up(self):
        """Apply a random weapon power-up when player touches weapon box."""
        # Randomly choose one of three effects (equal 1/3 chance each)
        effect_choice = random.randint(1, 3)

        if effect_choice == 1:
            # Shield Mode
            self.has_shield = True
            self.shield_timer = 2.0  # 2 seconds
            self.weapon_type = "none"
            return "SHIELD ACTIVATED"

        elif effect_choice == 2:
            # Anti-Bullet Gun Mode
            self.weapon_type = "gun_bullet"
            self.weapon_timer = 10.0  # 10 seconds
            self.has_shield = False
            return "BULLET GUN EQUIPPED"

        else:
            # Wall-Breaking Gun Mode
            self.weapon_type = "gun_wall"
            self.weapon_timer = 10.0  # 10 seconds
            self.has_shield = False
            return "WALL BREAKER EQUIPPED"

    def update_weapon_system(self, delta_time: float):
        """Update weapon system timers and effects."""
        # Update shield timer
        if self.has_shield:
            self.shield_timer -= delta_time
            if self.shield_timer <= 0:
                self.has_shield = False

        # Update weapon timer
        if self.weapon_type != "none":
            self.weapon_timer -= delta_time
            if self.weapon_timer <= 0:
                self.weapon_type = "none"

        # Update weapon message timer
        if self.weapon_message_timer > 0:
            self.weapon_message_timer -= delta_time

        # Update player bullets
        for bullet in self.player_bullets[:]:
            bullet.update(delta_time)

            # Check if bullet is out of bounds
            if bullet.is_out_of_bounds(self.game_state.rows, self.game_state.cols):
                self.player_bullets.remove(bullet)
                continue

            # Check bullet collisions based on weapon type
            bullet_pos = bullet.get_position()
            bullet_grid_pos = bullet.get_grid_position()

            if self.weapon_type == "gun_bullet":
                # Anti-bullet gun: destroy enemy bullets and enemies
                for enemy_bullet in self.game_state.bullets[:]:
                    enemy_bullet_pos = enemy_bullet.get_position()
                    distance = math.sqrt((bullet_pos[0] - enemy_bullet_pos[0])**2 +
                                         (bullet_pos[1] - enemy_bullet_pos[1])**2)
                    if distance < 0.5:
                        self.game_state.bullets.remove(enemy_bullet)
                        self.player_bullets.remove(bullet)
                        break

                # Check enemy collisions
                for enemy_pos in self.game_state.enemies[:]:
                    enemy_x, enemy_y = enemy_pos[1], enemy_pos[0]
                    distance = math.sqrt((bullet_pos[0] - enemy_x - 0.5)**2 +
                                         (bullet_pos[1] - enemy_y - 0.5)**2)
                    if distance < 0.5:
                        self.game_state.enemies.remove(enemy_pos)
                        self.game_state.grid[enemy_pos[0]][enemy_pos[1]] = "."
                        self.player_bullets.remove(bullet)
                        self.game_state.score += 15
                        break

            elif self.weapon_type == "gun_wall":
                # Wall-breaking gun: destroy walls only
                if (0 <= bullet_grid_pos[0] < self.game_state.rows and
                        0 <= bullet_grid_pos[1] < self.game_state.cols):
                    if self.game_state.grid[bullet_grid_pos[0]][bullet_grid_pos[1]] == "#":
                        self.game_state.grid[bullet_grid_pos[0]
                                             ][bullet_grid_pos[1]] = "."
                        self.player_bullets.remove(bullet)
                        self.game_state.score += 5
                        continue

    def can_player_shoot(self) -> bool:
        """Check if player can shoot based on cooldown."""
        current_time = time.time()
        return (current_time - self.last_player_shot >= self.player_shot_cooldown and
                self.weapon_type != "none")

    def player_shoot(self, mouse_pos: Tuple[int, int]):
        """Player shoots a bullet towards mouse position."""
        if not self.can_player_shoot():
            return

        # Calculate angle to mouse position
        player_x = self.game_state.player_pos[1] * \
            self.cell_size + self.cell_size // 2 + self.grid_x
        player_y = self.game_state.player_pos[0] * \
            self.cell_size + self.cell_size // 2 + self.grid_y

        mouse_x, mouse_y = mouse_pos

        # Calculate angle
        dx = mouse_x - player_x
        dy = mouse_y - player_y
        angle = math.atan2(dy, dx)

        # Create bullet at player position
        from game_state import Bullet
        bullet = Bullet(
            self.game_state.player_pos[1] + 0.5, self.game_state.player_pos[0] + 0.5, angle, speed=0.4)

        # Set bullet color based on weapon type
        if self.weapon_type == "gun_bullet":
            bullet.color = (0, 0, 255)  # Blue
        elif self.weapon_type == "gun_wall":
            bullet.color = (255, 165, 0)  # Orange

        self.player_bullets.append(bullet)
        self.last_player_shot = time.time()

    def get_player_bullets(self):
        """Get all active player bullets."""
        return self.player_bullets

    def _generate_enemy_variants(self):
        """Generate different types of enemies with scaling difficulty."""
        self.enemy_variants = []

        # Scale enemy count with level
        base_enemies = 2
        # Increase every 3 levels
        enemy_scaling = max(1, self.current_level // 3)
        num_enemies = base_enemies + enemy_scaling

        # For very high levels, cap enemy count to prevent overcrowding
        max_enemies = min(
            8, (self.game_state.rows + self.game_state.cols) // 4)
        num_enemies = min(num_enemies, max_enemies)

        enemy_types = list(EnemyType)

        for _ in range(num_enemies):
            enemy_type = random.choice(enemy_types)
            attempts = 0

            while attempts < 50:
                r = random.randint(1, self.game_state.rows - 2)
                c = random.randint(1, self.game_state.cols - 2)

                if self.game_state.grid[r][c] == ".":
                    # Create enemy variant with level-based adjustments
                    move_interval = self._get_enemy_move_interval(enemy_type)
                    shoot_interval = self._get_enemy_shoot_interval(enemy_type)

                    # Disable movement for first 3 levels
                    if self.current_level <= 3:
                        move_interval = float('inf')  # No movement

                    # Scale difficulty for higher levels
                    if self.current_level > 5:
                        # Removed the 20% faster shooting to maintain 40% slowdown
                        pass

                    enemy_variant = {
                        'type': enemy_type,
                        'position': (r, c),
                        'last_move': time.time(),
                        'move_interval': move_interval,
                        'shoot_interval': shoot_interval
                    }
                    self.enemy_variants.append(enemy_variant)
                    self.game_state.grid[r][c] = "E"
                    break
                attempts += 1

    def _get_enemy_move_interval(self, enemy_type: EnemyType) -> float:
        """Get move interval for enemy type."""
        intervals = {
            EnemyType.CHASER_BOT: 0.8,
            EnemyType.SNIPER_BOT: float('inf'),  # Doesn't move
            EnemyType.KAMIKAZE_BOT: 0.5
        }
        return intervals.get(enemy_type, 1.0)

    def _get_enemy_shoot_interval(self, enemy_type: EnemyType) -> float:
        """Get shoot interval for enemy type."""
        intervals = {
            EnemyType.CHASER_BOT: 2.1,  # 40% slower (was 1.5)
            EnemyType.SNIPER_BOT: 0.42,  # 40% slower (was 0.3)
            EnemyType.KAMIKAZE_BOT: 0.0  # Doesn't shoot
        }
        return intervals.get(enemy_type, 1.0)

    def _generate_moving_obstacles(self):
        """Generate moving obstacles for the level."""
        self.moving_obstacles = []
        num_obstacles = random.randint(1, 3)

        for _ in range(num_obstacles):
            attempts = 0
            while attempts < 50:
                r = random.randint(1, self.game_state.rows - 2)
                c = random.randint(1, self.game_state.cols - 2)

                if self.game_state.grid[r][c] == ".":
                    switch_interval = random.uniform(0.8, 2.0)
                    obstacle = MovingObstacle(c, r, switch_interval)
                    self.moving_obstacles.append(obstacle)
                    break
                attempts += 1

    def load_assets(self):
        """Load sprite images and background."""
        assets_dir = "assets"

        if not os.path.exists(assets_dir):
            os.makedirs(assets_dir)
            print(
                f"Created {assets_dir} directory. Please add your images there!")

        # Load sprites
        sprite_files = {
            "player": "finalplayer.png",
            "enemy": "Ulenemy.png",
            "weapon": "Ulweapon.png",
            "exit": "Exit Sign-1.png",
            "wall": "Ulwall.png",
            "bullet": "bullet.png"
        }

        for sprite_name, filename in sprite_files.items():
            filepath = os.path.join(assets_dir, filename)
            if os.path.exists(filepath):
                try:
                    image = pygame.image.load(filepath)
                    scaled_image = pygame.transform.scale(
                        image, (self.cell_size, self.cell_size)
                    )
                    self.sprites[sprite_name] = scaled_image
                    print(f"Loaded {filename}")
                except pygame.error as e:
                    print(f"Error loading {filename}: {e}")
                    self.sprites[sprite_name] = None
            else:
                print(f"Missing {filename} - using color fallback")
                self.sprites[sprite_name] = None

        # Load power-up sprites (create placeholders if missing)
        power_up_files = {
            PowerUpType.SHIELD: "shield.png",
            PowerUpType.TELEPORT: "teleport.png",
            PowerUpType.SLOWMO: "slowmo.png",
            PowerUpType.MAGNET: "magnet.png"
        }

        for power_type, filename in power_up_files.items():
            filepath = os.path.join(assets_dir, filename)
            if os.path.exists(filepath):
                try:
                    image = pygame.image.load(filepath)
                    scaled_image = pygame.transform.scale(
                        image, (self.cell_size, self.cell_size)
                    )
                    self.power_up_sprites[power_type] = scaled_image
                    print(f"Loaded {filename}")
                except pygame.error as e:
                    print(f"Error loading {filename}: {e}")
                    self.power_up_sprites[power_type] = None
            else:
                print(f"Missing {filename} - using color fallback")
                self.power_up_sprites[power_type] = None

        # Load background
        background_path = os.path.join(assets_dir, "background.png")
        if os.path.exists(background_path):
            try:
                self.background = pygame.image.load(background_path)
                self.background = pygame.transform.scale(
                    self.background, (self.width, self.height)
                )
                print("Loaded background.png")
            except pygame.error as e:
                print(f"Error loading background: {e}")
                self.background = None
        else:
            print("Missing background.png - using solid color")
            self.background = None

        # Load grid background
        grid_bg_path = os.path.join(assets_dir, "final_background.png")
        if os.path.exists(grid_bg_path):
            try:
                self.grid_background = pygame.image.load(grid_bg_path)
                # Scale to current grid size
                self.grid_background = pygame.transform.scale(
                    self.grid_background, (self.grid_width, self.grid_height)
                )
                print("Loaded final_background.png")
            except pygame.error as e:
                print(f"Error loading final_background.png: {e}")
                self.grid_background = None
        else:
            print("Missing final_background image - using solid color")
            self.grid_background = None

    def handle_events(self):
        """Handle pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False

                elif event.key == pygame.K_r:
                    self._restart_level()

                elif event.key == pygame.K_p:
                    self.show_path = not self.show_path

                elif event.key == pygame.K_i:
                    self.use_images = not self.use_images
                    print(f"Using images: {self.use_images}")

                elif event.key == pygame.K_n:
                    self._next_level()

                elif not self.game_state.game_over and not self.level_complete:
                    # Manual player movement (Arrow Keys + WASD)
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        self._move_player("up")
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        self._move_player("down")
                    elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        self._move_player("left")
                    elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        self._move_player("right")
                    elif event.key == pygame.K_SPACE:
                        # Shoot in the direction player is facing (for regular weapon)
                        self.game_state.player_shoot_direction()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and not self.game_state.game_over and not self.level_complete:  # Left click
                    # Player shoot
                    mouse_pos = pygame.mouse.get_pos()
                    self.player_shoot(mouse_pos)

        return True

    def _move_player(self, direction: str):
        """Move player with power-up effects."""
        if self.game_state.game_over or self.level_complete:
            return

        # Check for magnet power-up effect
        if self.magnet_active:
            self._collect_nearby_score_tiles()

        # Move player
        success = self.game_state.move_player(direction)

        if success:
            # Check for power-up collection
            self._check_power_up_collection()

            # Check for weapon box collection
            self._check_weapon_box_collection()

            # Check for victory
            if self.game_state.victory:
                self._complete_level()

    def _collect_nearby_score_tiles(self):
        """Collect all score tiles within 2-tile radius (magnet power-up)."""
        player_r, player_c = self.game_state.player_pos
        collected = 0

        for r in range(max(0, player_r - 2), min(self.game_state.rows, player_r + 3)):
            for c in range(max(0, player_c - 2), min(self.game_state.cols, player_c + 3)):
                if self.game_state.grid[r][c] == "W":  # Weapon/score tile
                    self.game_state.grid[r][c] = "."
                    self.game_state.score += 5
                    collected += 1

        if collected > 0:
            print(f"Magnet collected {collected} score tiles!")

    def _check_power_up_collection(self):
        """Check if player collected a power-up."""
        player_r, player_c = self.game_state.player_pos

        for power_up in self.power_ups[:]:
            if power_up.get_position() == (player_r, player_c) and power_up.active:
                self._activate_power_up(power_up)
                power_up.active = False
                # Keep player on grid
                self.game_state.grid[player_r][player_c] = "P"
                self.power_ups.remove(power_up)

    def _check_weapon_box_collection(self):
        """Check if player collected a weapon box."""
        player_r, player_c = self.game_state.player_pos

        for weapon_box in self.weapon_boxes[:]:
            if weapon_box["position"] == (player_r, player_c):
                weapon_message = self.apply_weapon_power_up()
                self.weapon_boxes.remove(weapon_box)
                self.game_state.score += 10
                # Remove from grid
                self.game_state.grid[player_r][player_c] = "P"
                # Store message for UI display
                self.last_weapon_message = weapon_message
                self.weapon_message_timer = 1.5  # 1.5 seconds display time
                print(f"Weapon acquired: {weapon_message}")

    def _activate_power_up(self, power_up: PowerUp):
        """Activate a power-up effect."""
        if power_up.power_type == PowerUpType.SHIELD:
            self.shield_active = True
            self.active_power_ups[PowerUpType.SHIELD] = 10.0  # 10 seconds
            print("Shield activated! You can take one hit!")

        elif power_up.power_type == PowerUpType.TELEPORT:
            self._teleport_player()
            print("Teleport activated!")

        elif power_up.power_type == PowerUpType.SLOWMO:
            self.slowmo_active = True
            self.active_power_ups[PowerUpType.SLOWMO] = 3.0  # 3 seconds
            print("Slow motion activated!")

        elif power_up.power_type == PowerUpType.MAGNET:
            self.magnet_active = True
            self.active_power_ups[PowerUpType.MAGNET] = 5.0  # 5 seconds
            print("Magnet activated!")

    def _teleport_player(self):
        """Teleport player to random open position."""
        open_positions = []

        for r in range(self.game_state.rows):
            for c in range(self.game_state.cols):
                if self.game_state.grid[r][c] in [".", "L"]:
                    open_positions.append((r, c))

        if open_positions:
            new_pos = random.choice(open_positions)
            old_r, old_c = self.game_state.player_pos

            # Update grid
            self.game_state.grid[old_r][old_c] = "."
            self.game_state.grid[new_pos[0]][new_pos[1]] = "P"
            self.game_state.player_pos = new_pos

    def _complete_level(self):
        """Handle level completion."""
        self.level_complete = True
        self.level_transition_timer = time.time()
        print(f"Level {self.current_level} completed!")

    def _next_level(self):
        """Advance to next level - infinite progression."""
        self.current_level += 1
        self.level_complete = False
        self._initialize_level()
        print(f"Advanced to Level {self.current_level}!")

    def _restart_level(self):
        """Restart current level."""
        self.level_complete = False
        self._initialize_level()

    def update_bullets(self):
        """Update all bullets and handle collisions."""
        current_time = time.time()
        delta_time = 0.1  # Fixed time step for bullet updates

        # Update weapon system
        self.update_weapon_system(delta_time)

        # Update existing bullets
        for bullet in self.game_state.bullets[:]:
            bullet.update(delta_time)

            # Check if bullet is out of bounds
            if bullet.is_out_of_bounds(self.game_state.rows, self.game_state.cols):
                self.game_state.bullets.remove(bullet)
                continue

            # Check if bullet hits player
            bullet_pos = bullet.get_position()
            player_x, player_y = self.game_state.player_pos[1], self.game_state.player_pos[0]

            # Check collision with player (using small radius)
            distance = math.sqrt((bullet_pos[0] - player_x - 0.5)**2 +
                                 (bullet_pos[1] - player_y - 0.5)**2)
            if distance < 0.5:  # Collision radius
                # Check if player has shield active
                if self.has_shield:
                    # Shield blocks the bullet
                    self.game_state.bullets.remove(bullet)
                    continue
                else:
                    # Player is hit
                    self.game_state.game_over = True
                    self.game_state.bullets.remove(bullet)
                    return

            # Check if bullet hits a wall
            bullet_grid_pos = bullet.get_grid_position()
            if (0 <= bullet_grid_pos[0] < self.game_state.rows and
                    0 <= bullet_grid_pos[1] < self.game_state.cols):
                if self.game_state.grid[bullet_grid_pos[0]][bullet_grid_pos[1]] == "#":
                    # Don't remove bullets when they hit walls - let them continue
                    continue

        # Update enemy aiming and shooting
        for enemy in self.game_state.armed_enemies:
            if enemy.get_position() in self.game_state.enemies:
                enemy.update_aim(self.game_state.player_pos)
                new_bullet = enemy.shoot()
                if new_bullet:
                    self.game_state.bullets.append(new_bullet)

    def update_power_ups(self):
        """Update power-up durations."""
        current_time = time.time()

        for power_type, duration in list(self.active_power_ups.items()):
            self.active_power_ups[power_type] = duration - 0.016  # ~60 FPS

            if self.active_power_ups[power_type] <= 0:
                del self.active_power_ups[power_type]

                # Deactivate power-up effects
                if power_type == PowerUpType.SHIELD:
                    self.shield_active = False
                    print("Shield deactivated!")
                elif power_type == PowerUpType.SLOWMO:
                    self.slowmo_active = False
                    print("Slow motion deactivated!")
                elif power_type == PowerUpType.MAGNET:
                    self.magnet_active = False
                    print("Magnet deactivated!")

    def update_moving_obstacles(self):
        """Update moving obstacles."""
        for obstacle in self.moving_obstacles:
            obstacle.update()

            # Update grid representation
            r, c = obstacle.get_position()
            self.game_state.grid[r][c] = obstacle.get_grid_char()

    def update_enemy_variants(self):
        """Update enemy variant behaviors."""
        current_time = time.time()
        player_pos = self.game_state.player_pos

        for enemy in self.enemy_variants:
            enemy_r, enemy_c = enemy['position']

            # Check if enemy should move
            if (current_time - enemy['last_move'] >= enemy['move_interval'] and
                    enemy['type'] != EnemyType.SNIPER_BOT):

                # Move enemy based on type
                if enemy['type'] == EnemyType.CHASER_BOT:
                    self._move_chaser_bot(enemy, player_pos)
                elif enemy['type'] == EnemyType.KAMIKAZE_BOT:
                    self._move_kamikaze_bot(enemy, player_pos)

                enemy['last_move'] = current_time

    def _move_chaser_bot(self, enemy: dict, player_pos: Tuple[int, int]):
        """Move chaser bot towards player."""
        enemy_r, enemy_c = enemy['position']
        player_r, player_c = player_pos

        # Simple pathfinding: move towards player
        new_r, new_c = enemy_r, enemy_c

        if enemy_r < player_r and self._can_move_to(enemy_r + 1, enemy_c):
            new_r = enemy_r + 1
        elif enemy_r > player_r and self._can_move_to(enemy_r - 1, enemy_c):
            new_r = enemy_r - 1
        elif enemy_c < player_c and self._can_move_to(enemy_r, enemy_c + 1):
            new_c = enemy_c + 1
        elif enemy_c > player_c and self._can_move_to(enemy_r, enemy_c - 1):
            new_c = enemy_c - 1

        if (new_r, new_c) != (enemy_r, enemy_c):
            # Update grid
            self.game_state.grid[enemy_r][enemy_c] = "."
            self.game_state.grid[new_r][new_c] = "E"
            enemy['position'] = (new_r, new_c)

    def _move_kamikaze_bot(self, enemy: dict, player_pos: Tuple[int, int]):
        """Move kamikaze bot towards player."""
        enemy_r, enemy_c = enemy['position']
        player_r, player_c = player_pos

        # Move directly towards player
        new_r, new_c = enemy_r, enemy_c

        if enemy_r < player_r and self._can_move_to(enemy_r + 1, enemy_c):
            new_r = enemy_r + 1
        elif enemy_r > player_r and self._can_move_to(enemy_r - 1, enemy_c):
            new_r = enemy_r - 1
        elif enemy_c < player_c and self._can_move_to(enemy_r, enemy_c + 1):
            new_c = enemy_c + 1
        elif enemy_c > player_c and self._can_move_to(enemy_r, enemy_c - 1):
            new_c = enemy_c - 1

        if (new_r, new_c) != (enemy_r, enemy_c):
            # Update grid
            self.game_state.grid[enemy_r][enemy_c] = "."
            self.game_state.grid[new_r][new_c] = "E"
            enemy['position'] = (new_r, new_c)

            # Check if close to player for explosion
            distance = abs(new_r - player_r) + abs(new_c - player_c)
            if distance <= 1:
                self.game_state.game_over = True
                print("Kamikaze explosion!")

    def _can_move_to(self, r: int, c: int) -> bool:
        """Check if enemy can move to position."""
        return (0 <= r < self.game_state.rows and
                0 <= c < self.game_state.cols and
                self.game_state.grid[r][c] in [".", "L", "W"])

    def draw_cell(self, x: int, y: int, cell: str):
        """Draw a single cell with image or color."""
        # Map cell types to sprite names
        cell_to_sprite = {
            "P": "player",
            "E": "enemy",
            "W": "weapon",
            "X": "exit",
            "#": "wall"
        }

        sprite_name = cell_to_sprite.get(cell)
        colors = self.theme_colors[self.current_theme]

        # Handle power-ups
        if cell in ["S", "T", "M", "G"]:
            self._draw_power_up_cell(x, y, cell)
            return

        # Handle weapon boxes (yellow color)
        if cell == "W":
            # Check if this is a weapon box
            is_weapon_box = False
            for weapon_box in self.weapon_boxes:
                if weapon_box["position"] == (y // self.cell_size, x // self.cell_size):
                    is_weapon_box = True
                    break

            if is_weapon_box:
                # Draw weapon box in yellow
                pygame.draw.rect(
                    self.screen, (255, 255, 0),
                    (x, y, self.cell_size, self.cell_size)
                )
                # Draw border
                pygame.draw.rect(
                    self.screen, (255, 255, 0),
                    (x, y, self.cell_size, self.cell_size), 2
                )
                return

        if (self.use_images and sprite_name and sprite_name in self.sprites and
                self.sprites[sprite_name] is not None):
            self.screen.blit(self.sprites[sprite_name], (x, y))
        else:
            # Only draw colored cells for non-empty spaces
            if cell != ".":  # Don't draw gray for empty spaces
                color = colors["empty"]
                if cell == "#":
                    color = colors["wall"]
                elif cell == "P":
                    color = colors["player"]
                elif cell == "E":
                    color = colors["enemy"]
                elif cell == "W":
                    color = colors["weapon"]
                elif cell == "X":
                    color = colors["exit"]
                elif cell == "L":
                    color = colors["landmark"]

                pygame.draw.rect(
                    self.screen, color,
                    (x, y, self.cell_size, self.cell_size)
                )

        # Draw cell border only for non-empty cells
        if cell != ".":
            border_color = (100, 100, 100)
            if cell == "L":
                # Theme-specific landmark borders
                border_color = colors["landmark"]
            pygame.draw.rect(
                self.screen, border_color,
                (x, y, self.cell_size, self.cell_size), 2
            )

    def _draw_power_up_cell(self, x: int, y: int, cell: str):
        """Draw a power-up cell."""
        colors = self.theme_colors[self.current_theme]

        # Map cell to power-up type
        cell_to_power = {
            "S": PowerUpType.SHIELD,
            "T": PowerUpType.TELEPORT,
            "M": PowerUpType.SLOWMO,
            "G": PowerUpType.MAGNET
        }

        power_type = cell_to_power.get(cell)
        if power_type and power_type in self.power_up_sprites and self.power_up_sprites[power_type]:
            self.screen.blit(self.power_up_sprites[power_type], (x, y))
        else:
            # Color fallback for power-ups
            power_colors = {
                PowerUpType.SHIELD: (0, 255, 255),    # Cyan
                PowerUpType.TELEPORT: (255, 0, 255),   # Magenta
                PowerUpType.SLOWMO: (255, 255, 0),     # Yellow
                PowerUpType.MAGNET: (255, 165, 0)      # Orange
            }
            color = power_colors.get(power_type, (255, 255, 255))
            pygame.draw.rect(
                self.screen, color,
                (x, y, self.cell_size, self.cell_size)
            )

        # Draw border
        pygame.draw.rect(
            self.screen, (255, 255, 255),
            (x, y, self.cell_size, self.cell_size), 3
        )

    def draw_bullets(self):
        """Draw all active bullets."""
        bullets = self.game_state.get_bullets()

        for bullet in bullets:
            bullet_x, bullet_y = bullet.get_position()

            screen_x = self.grid_x + bullet_x * self.cell_size
            screen_y = self.grid_y + bullet_y * self.cell_size

            if (self.use_images and "bullet" in self.sprites and
                    self.sprites["bullet"] is not None):
                bullet_size = self.cell_size // 3
                bullet_image = pygame.transform.scale(
                    self.sprites["bullet"], (bullet_size, bullet_size)
                )
                bullet_rect = bullet_image.get_rect(
                    center=(screen_x + self.cell_size // 2,
                            screen_y + self.cell_size // 2)
                )
                self.screen.blit(bullet_image, bullet_rect)
            else:
                bullet_center = (int(screen_x + self.cell_size // 2),
                                 int(screen_y + self.cell_size // 2))
                pygame.draw.circle(self.screen, (255, 0, 0), bullet_center, 5)

    def draw_player_bullets(self):
        """Draw all active player bullets."""
        player_bullets = self.get_player_bullets()

        for bullet in player_bullets:
            bullet_x, bullet_y = bullet.get_position()

            screen_x = self.grid_x + bullet_x * self.cell_size
            screen_y = self.grid_y + bullet_y * self.cell_size

            bullet_center = (int(screen_x + self.cell_size // 2),
                             int(screen_y + self.cell_size // 2))

            # Use bullet color based on weapon type
            bullet_color = bullet.color if hasattr(
                bullet, 'color') else (0, 0, 255)
            pygame.draw.circle(self.screen, bullet_color, bullet_center, 6)

    def draw_weapon_system_ui(self):
        """Draw weapon system UI elements."""
        # Draw weapon notification
        if self.weapon_message_timer > 0:
            message = self.last_weapon_message
            if message:
                # Create notification text
                notification_font = pygame.font.Font(None, 36)
                text_surface = notification_font.render(
                    message, True, (255, 255, 255))
                text_rect = text_surface.get_rect()

                # Position at top center of screen
                text_rect.centerx = self.width // 2
                text_rect.y = 20

                # Draw background box
                bg_rect = pygame.Rect(
                    text_rect.x - 10, text_rect.y - 5,
                    text_rect.width + 20, text_rect.height + 10
                )
                pygame.draw.rect(self.screen, (0, 0, 0), bg_rect)
                pygame.draw.rect(self.screen, (255, 255, 0), bg_rect, 2)

                # Draw text
                self.screen.blit(text_surface, text_rect)

        # Draw weapon status
        if self.weapon_type != "none":
            weapon_text = f"WEAPON: {self.weapon_type.upper()}"
            if self.weapon_timer > 0:
                weapon_text += f" ({self.weapon_timer:.1f}s)"

            weapon_surface = pygame.font.Font(None, 24).render(
                weapon_text, True, (255, 255, 0))
            self.screen.blit(weapon_surface, (10, 200))

        # Draw shield status
        if self.has_shield:
            shield_text = f"SHIELD: {self.shield_timer:.1f}s"
            shield_surface = pygame.font.Font(None, 24).render(
                shield_text, True, (0, 255, 255))
            self.screen.blit(shield_surface, (10, 220))

    def draw_grid(self):
        """Draw the maze grid."""
        grid = self.game_state.get_grid()

        # Draw grid background image if available
        if (hasattr(self, 'grid_background') and
                self.grid_background is not None):
            self.screen.blit(self.grid_background, (self.grid_x, self.grid_y))
        else:
            # Fallback: draw theme background for grid area
            colors = self.theme_colors[self.current_theme]
            pygame.draw.rect(
                self.screen, colors["empty"],
                (self.grid_x, self.grid_y, self.grid_width, self.grid_height)
            )

        # Draw grid cells on top
        for r in range(self.game_state.rows):
            for c in range(self.game_state.cols):
                x = self.grid_x + c * self.cell_size
                y = self.grid_y + r * self.cell_size

                cell = grid[r][c]
                self.draw_cell(x, y, cell)

    def draw_background(self):
        """Draw background image or solid color."""
        colors = self.theme_colors[self.current_theme]

        if self.background is not None and self.use_images:
            self.screen.blit(self.background, (0, 0))
        else:
            self.screen.fill(colors["background"])

    def draw_ui(self):
        """Draw UI elements."""
        status = self.game_state.get_game_status()
        colors = self.theme_colors[self.current_theme]

        # Draw level transition message
        if self.level_complete:
            self._draw_level_transition()
            return

            # Draw UI panel - fixed width and positioned to avoid grid overlap
        panel_width = 220  # Fixed width as requested
        panel_height = 200  # Fixed height for consistency

        # Position panel to the right of the grid with padding
        panel_x = self.grid_x + self.grid_width + 20  # 20px padding from grid

        # If panel would go off-screen or overlap with grid, adjust position
        if panel_x + panel_width > self.width - 10:
            # Try positioning above the grid
            if self.grid_y > panel_height + 20:
                panel_x = self.grid_x + 20
                panel_y = self.grid_y - panel_height - 20
            else:
                # Position at top-right corner
                panel_x = self.width - panel_width - 10
                panel_y = 10
        else:
            panel_y = 10  # Top padding

        # Calculate required text content
        status_texts = [
            f"Level: {self.current_level}",
            f"Score: {status['score']}",
            f"Weapon: {'Yes' if status['has_weapon'] else 'No'}",
            f"Enemies: {status['enemies_remaining']}",
            f"Weapon Boxes: {len(self.weapon_boxes)}",
            f"Theme: {self.current_theme.value}",
            f"Grid: {self.grid_size[0]}x{self.grid_size[1]}"
        ]

        # Add weapon system status
        if self.weapon_type != "none":
            weapon_text = f"WEAPON: {self.weapon_type.upper()}"
            if self.weapon_timer > 0:
                weapon_text += f" ({self.weapon_timer:.1f}s)"
            status_texts.append(weapon_text)

        if self.has_shield:
            shield_text = f"SHIELD: {self.shield_timer:.1f}s"
            status_texts.append(shield_text)

        # Create darker semi-transparent panel background for better visibility
        ui_surface = pygame.Surface((panel_width, panel_height))
        ui_surface.set_alpha(230)  # More opaque for better contrast
        ui_surface.fill(colors["ui_bg"])
        self.screen.blit(ui_surface, (panel_x, panel_y))

        # Draw drop shadow effect (subtle dark border)
        shadow_surface = pygame.Surface((panel_width + 4, panel_height + 4))
        shadow_surface.set_alpha(100)
        shadow_surface.fill((0, 0, 0))
        self.screen.blit(shadow_surface, (panel_x + 2, panel_y + 2))

        # Draw main border with title area
        pygame.draw.rect(self.screen, (180, 180, 180),
                         (panel_x, panel_y, panel_width, panel_height), 2)

        # Draw title bar with darker background
        title_rect = pygame.Rect(panel_x, panel_y, panel_width, 25)
        pygame.draw.rect(self.screen, (60, 60, 60), title_rect)
        pygame.draw.rect(self.screen, (180, 180, 180), title_rect, 1)

        # Draw title text centered
        title_surface = self.small_font.render("STATUS", True, colors["text"])
        title_rect = title_surface.get_rect(
            center=(panel_x + panel_width // 2, panel_y + 12))
        self.screen.blit(title_surface, title_rect)

        # Game status text with compact spacing for square panel
        y_offset = panel_y + 35  # Start below title bar
        for text in status_texts:
            surface = self.small_font.render(text, True, colors["text"])
            # Center text horizontally in the square panel
            text_rect = surface.get_rect(
                center=(panel_x + panel_width // 2, y_offset))
            self.screen.blit(surface, text_rect)
            y_offset += 18

        # Draw active power-ups with compact spacing
        if self.active_power_ups:
            y_offset += 4  # Small spacing before power-ups section
            power_text = "Power-ups:"
            surface = self.small_font.render(power_text, True, colors["text"])
            text_rect = surface.get_rect(
                center=(panel_x + panel_width // 2, y_offset))
            self.screen.blit(surface, text_rect)
            y_offset += 18

            for power_type, duration in self.active_power_ups.items():
                power_name = power_type.value.title()
                time_left = f"{duration:.1f}s"
                power_text = f"{power_name}: {time_left}"
                surface = self.small_font.render(
                    power_text, True, colors["text"])
                text_rect = surface.get_rect(
                    center=(panel_x + panel_width // 2, y_offset))
                self.screen.blit(surface, text_rect)
                y_offset += 16

        # Game over message
        if status["game_over"]:
            if status["victory"]:
                message = "VICTORY! You escaped the maze!"
                color = (0, 255, 0)
            else:
                if self.shield_active:
                    message = "Shield absorbed the hit! You're safe!"
                    color = (0, 255, 255)
                    self.shield_active = False
                    self.game_state.game_over = False
                else:
                    message = "GAME OVER! You were defeated!"
                    color = (255, 0, 0)

            # Draw background for message
            text_surface = self.font.render(message, True, color)
            text_rect = text_surface.get_rect(
                center=(self.width // 2, self.height // 2))

            # Draw background box
            bg_rect = pygame.Rect(
                text_rect.x - 20, text_rect.y - 10,
                text_rect.width + 40, text_rect.height + 20)
            pygame.draw.rect(self.screen, (0, 0, 0), bg_rect)
            pygame.draw.rect(self.screen, color, bg_rect, 3)

            self.screen.blit(text_surface, text_rect)

            # Add restart instruction
            restart_text = "Press R to restart, N for next level, or ESC to quit"
            restart_surface = self.small_font.render(
                restart_text, True, (255, 255, 255))
            restart_rect = restart_surface.get_rect(
                center=(self.width // 2, self.height // 2 + 40))
            self.screen.blit(restart_surface, restart_rect)

    def _draw_level_transition(self):
        """Draw level transition message."""
        current_time = time.time()
        elapsed = current_time - self.level_transition_timer

        if elapsed >= self.transition_duration:
            self._next_level()
            return

        # Fade effect
        alpha = int(255 * (1 - elapsed / self.transition_duration))

        # Create overlay surface
        overlay = pygame.Surface((self.width, self.height))
        overlay.set_alpha(alpha)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        # Draw level complete message
        message = f"Level {self.current_level} Complete!"
        text_surface = self.large_font.render(message, True, (0, 255, 0))
        text_rect = text_surface.get_rect(
            center=(self.width // 2, self.height // 2))
        self.screen.blit(text_surface, text_rect)

        # Draw next level info
        next_level_text = f"Next: Level {self.current_level + 1}"
        next_surface = self.font.render(next_level_text, True, (255, 255, 255))
        next_rect = next_surface.get_rect(
            center=(self.width // 2, self.height // 2 + 50))
        self.screen.blit(next_surface, next_rect)

    def run(self):
        """Main game loop."""
        clock = pygame.time.Clock()
        running = True

        while running:
            running = self.handle_events()
            self.update_bullets()
            self.update_power_ups()
            self.update_moving_obstacles()
            self.update_enemy_variants()
            self.draw_background()
            self.draw_grid()
            self.draw_bullets()
            self.draw_player_bullets()
            self.draw_weapon_system_ui()
            self.draw_ui()
            pygame.display.flip()
            clock.tick(60)

        pygame.quit()
        sys.exit()


def main():
    """Main function to run the large maze game."""
    print("Starting 2D Maze Game - Enhanced with Level System...")
    print("Controls: Arrow Keys/WASD, I, R, N, P, ESC")
    print("Weapon System: Left-click to shoot when weapon is equipped")
    print("Regular Weapon: Spacebar to shoot in facing direction")
    print()
    print("FEATURES:")
    print("- Infinite level progression with increasing difficulty")
    print("- Multiple themes (Galaxy, Lava Zone, Ice Lab, Tech, Nature)")
    print("- Power-ups: Shield, Teleport, Slow Motion, Magnet")
    print("- Weapon System: Shield Mode, Anti-Bullet Gun, Wall-Breaking Gun")
    print("- Mouse-based aiming and shooting controls")
    print("- Regular Weapon: Shoot bullets in facing direction")
    print("- Enemy variants: Chaser Bot, Sniper Bot, Kamikaze Bot")
    print("- Moving obstacles and dynamic elements")
    print("- Adaptive grid sizing based on level")
    print("- Dynamic sprite scaling")
    print()

    game = LargeMazeGame()
    game.run()


if __name__ == "__main__":
    main()
