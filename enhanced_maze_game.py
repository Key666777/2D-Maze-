import pygame
import sys
import time
import os
import random
import math
from typing import Tuple, Optional, Dict, List
from enum import Enum
from collections import deque

# Import the existing game state but we'll enhance it
from game_state import GameState, Bullet, ArmedRobotEnemy


class Theme(Enum):
    """Game themes for different visual styles."""
    GALAXY = "galaxy"
    LAVA_ZONE = "lava_zone"
    ICE_LAB = "ice_lab"
    NATURE = "nature"
    TECH = "tech"
    FANTASY = "fantasy"


class PowerUpType(Enum):
    """Types of power-ups available in the game."""
    SHIELD = "shield"
    TELEPORT = "teleport"
    SLOWMO = "slowmo"
    MAGNET = "magnet"


class EnemyType(Enum):
    """Different types of enemies with unique behaviors."""
    CHASER = "chaser"
    SNIPER = "sniper"
    KAMIKAZE = "kamikaze"
    ARMED_ROBOT = "armed_robot"


class PowerUp:
    """Represents a power-up in the game."""

    def __init__(self, power_type: PowerUpType, x: int, y: int):
        self.power_type = power_type
        self.x = x
        self.y = y
        self.collected = False
        self.duration = 0.0  # For temporary effects

    def get_position(self) -> Tuple[int, int]:
        return (self.y, self.x)  # Return as (row, col) for grid compatibility


class ChaserEnemy:
    """Enemy that slowly follows the player through open paths."""

    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.move_interval = 1.0  # Move every 1 second
        self.last_move_time = time.time()

    def update(self, player_pos: Tuple[int, int], grid: List[List[str]]):
        """Update enemy position to move towards player."""
        current_time = time.time()
        if current_time - self.last_move_time >= self.move_interval:
            self._move_towards_player(player_pos, grid)
            self.last_move_time = current_time

    def _move_towards_player(self, player_pos: Tuple[int, int], grid: List[List[str]]):
        """Move towards player using simple pathfinding."""
        player_r, player_c = player_pos
        enemy_r, enemy_c = self.y, self.x

        # Simple movement: try to move in the direction of the player
        directions = []
        if player_r < enemy_r:
            directions.append((-1, 0))  # Up
        elif player_r > enemy_r:
            directions.append((1, 0))   # Down
        if player_c < enemy_c:
            directions.append((0, -1))  # Left
        elif player_c > enemy_c:
            directions.append((0, 1))   # Right

        # Try each direction
        for dr, dc in directions:
            new_r, new_c = enemy_r + dr, enemy_c + dc
            if (0 <= new_r < len(grid) and 0 <= new_c < len(grid[0]) and
                    grid[new_r][new_c] in [".", "L"]):
                # Update grid
                grid[enemy_r][enemy_c] = "."
                grid[new_r][new_c] = "E"
                self.y, self.x = new_r, new_c
                return

    def get_position(self) -> Tuple[int, int]:
        return (self.y, self.x)


class SniperEnemy:
    """Enemy that shoots faster bullets but doesn't move."""

    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        # Base shoot interval (will be doubled after each shot)
        self.base_shoot_interval = 0.42
        self.shoot_interval = self.base_shoot_interval
        self.last_shot_time = time.time()
        self.aim_angle = 0.0

    def update_aim(self, player_pos: Tuple[int, int]):
        """Update aim angle towards player."""
        dx = player_pos[1] - self.x
        dy = player_pos[0] - self.y

        if dx == 0 and dy == 0:
            return

        self.aim_angle = math.atan2(dy, dx)

    def can_shoot(self) -> bool:
        """Check if enemy can shoot based on timer."""
        current_time = time.time()
        return current_time - self.last_shot_time >= self.shoot_interval

    def shoot(self) -> Optional[Bullet]:
        """Create a new bullet if enough time has passed."""
        if self.can_shoot():
            self.last_shot_time = time.time()
            # Double the shoot interval for the next shot
            self.shoot_interval = self.shoot_interval * 2
            return Bullet(self.x + 0.5, self.y + 0.5, self.aim_angle, speed=0.156)
        return None

    def get_position(self) -> Tuple[int, int]:
        return (self.y, self.x)


class KamikazeEnemy:
    """Enemy that charges toward the player and explodes if close."""

    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.move_interval = 0.5  # Move every 0.5 seconds
        self.last_move_time = time.time()
        self.explosion_radius = 1.5  # Distance at which it explodes

    def update(self, player_pos: Tuple[int, int], grid: List[List[str]]) -> bool:
        """Update enemy position. Returns True if explosion should occur."""
        current_time = time.time()
        if current_time - self.last_move_time >= self.move_interval:
            # Check distance to player
            distance = math.sqrt(
                (player_pos[1] - self.x)**2 + (player_pos[0] - self.y)**2)
            if distance <= self.explosion_radius:
                return True  # Explode!

            self._move_towards_player(player_pos, grid)
            self.last_move_time = current_time
        return False

    def _move_towards_player(self, player_pos: Tuple[int, int], grid: List[List[str]]):
        """Move towards player more aggressively."""
        player_r, player_c = player_pos
        enemy_r, enemy_c = self.y, self.x

        # Move directly towards player
        dr = 0
        dc = 0
        if player_r < enemy_r:
            dr = -1
        elif player_r > enemy_r:
            dr = 1
        if player_c < enemy_c:
            dc = -1
        elif player_c > enemy_c:
            dc = 1

        new_r, new_c = enemy_r + dr, enemy_c + dc
        if (0 <= new_r < len(grid) and 0 <= new_c < len(grid[0]) and
                grid[new_r][new_c] in [".", "L"]):
            # Update grid
            grid[enemy_r][enemy_c] = "."
            grid[new_r][new_c] = "E"
            self.y, self.x = new_r, new_c

    def get_position(self) -> Tuple[int, int]:
        return (self.y, self.x)


class MovingObstacle:
    """Obstacle that moves or changes state over time."""

    def __init__(self, x: int, y: int, obstacle_type: str = "toggle"):
        self.x = x
        self.y = y
        self.obstacle_type = obstacle_type
        self.toggle_interval = 1.0  # Toggle every 1 second
        self.last_toggle_time = time.time()
        self.is_wall = True  # Current state

    def update(self, grid: List[List[str]]):
        """Update obstacle state."""
        current_time = time.time()
        if current_time - self.last_toggle_time >= self.toggle_interval:
            self.is_wall = not self.is_wall
            self.last_toggle_time = current_time

            # Update grid
            if self.is_wall:
                grid[self.y][self.x] = "#"
            else:
                grid[self.y][self.x] = "."

    def get_position(self) -> Tuple[int, int]:
        return (self.y, self.x)


class EnhancedGameState(GameState):
    """Enhanced game state with level system, themes, power-ups, and enemy variants."""

    def __init__(self, maze_size: Tuple[int, int] = (9, 9), difficulty_level: int = 1):
        super().__init__(maze_size, difficulty_level)

        # Enhanced features
        self.current_theme = Theme.GALAXY
        self.power_ups = []
        self.chaser_enemies = []
        self.sniper_enemies = []
        self.kamikaze_enemies = []
        self.moving_obstacles = []
        self.score_tiles = []
        self.weapon_boxes = []

        # Power-up effects
        self.shield_active = False
        self.shield_duration = 0.0
        self.slowmo_active = False
        self.slowmo_duration = 0.0
        self.magnet_active = False
        self.magnet_duration = 0.0

        # Level progression
        self.level_completed = False
        self.level_transition_time = 0.0

        # Weapon system UI
        self.last_weapon_message = ""
        self.weapon_message_timer = 0.0

        # Generate enhanced maze
        self._generate_enhanced_maze()

    def _calculate_maze_size(self) -> Tuple[int, int]:
        """Calculate maze size based on level."""
        base_size = 9
        size_increase = (self.difficulty_level - 1) * 2
        new_size = base_size + size_increase
        return (new_size, new_size)

    def _generate_enhanced_maze(self):
        """Generate maze with enhanced features."""
        # Update maze size based on level
        new_size = self._calculate_maze_size()
        if new_size != (self.rows, self.cols):
            self.rows, self.cols = new_size
            self.grid = []

        # Set theme based on level
        themes = list(Theme)
        self.current_theme = themes[(self.difficulty_level - 1) % len(themes)]

        # Generate base maze
        self._generate_maze()

        # Add enhanced features
        self._add_power_ups()
        self._add_weapon_boxes()
        self._add_enemy_variants()
        self._add_moving_obstacles()
        self._add_score_tiles()

    def _add_power_ups(self):
        """Add power-ups to the maze."""
        self.power_ups = []
        num_power_ups = random.randint(1, 3)
        power_up_types = list(PowerUpType)

        for _ in range(num_power_ups):
            power_type = random.choice(power_up_types)
            power_pos = self._place_element("P")  # Use 'P' for power-up
            if power_pos:
                power_up = PowerUp(power_type, power_pos[1], power_pos[0])
                self.power_ups.append(power_up)

    def _add_weapon_boxes(self):
        """Add weapon boxes to the maze."""
        self.weapon_boxes = []
        num_weapon_boxes = random.randint(2, 4)  # 2-4 weapon boxes per level

        for _ in range(num_weapon_boxes):
            weapon_pos = self._place_element_improved(
                "B", min_distance=3)  # Use 'B' for weapon box
            if weapon_pos:
                self.weapon_boxes.append(weapon_pos)
            else:
                break

    def _add_enemy_variants(self):
        """Add different types of enemies."""
        self.chaser_enemies = []
        self.sniper_enemies = []
        self.kamikaze_enemies = []

        # Calculate enemy count based on level
        base_enemy_count = max(2, (self.rows + self.cols) // 8)
        total_enemies = base_enemy_count + (self.difficulty_level - 1)

        enemy_types = list(EnemyType)

        for _ in range(total_enemies):
            enemy_type = random.choice(enemy_types)
            enemy_pos = self._place_element("E")

            if enemy_pos:
                if enemy_type == EnemyType.CHASER:
                    enemy = ChaserEnemy(enemy_pos[1], enemy_pos[0])
                    self.chaser_enemies.append(enemy)
                elif enemy_type == EnemyType.SNIPER:
                    enemy = SniperEnemy(enemy_pos[1], enemy_pos[0])
                    self.sniper_enemies.append(enemy)
                elif enemy_type == EnemyType.KAMIKAZE:
                    enemy = KamikazeEnemy(enemy_pos[1], enemy_pos[0])
                    self.kamikaze_enemies.append(enemy)
                elif enemy_type == EnemyType.ARMED_ROBOT:
                    # Use existing armed robot logic
                    enemy = ArmedRobotEnemy(enemy_pos[1], enemy_pos[0])
                    self.armed_enemies.append(enemy)

    def _add_moving_obstacles(self):
        """Add moving obstacles to the maze."""
        self.moving_obstacles = []
        num_obstacles = random.randint(1, 3)

        for _ in range(num_obstacles):
            obstacle_pos = self._place_element("O")  # Use 'O' for obstacle
            if obstacle_pos:
                obstacle = MovingObstacle(obstacle_pos[1], obstacle_pos[0])
                self.moving_obstacles.append(obstacle)

    def _add_score_tiles(self):
        """Add score tiles to the maze."""
        self.score_tiles = []
        num_score_tiles = random.randint(3, 6)

        for _ in range(num_score_tiles):
            score_pos = self._place_element("S")  # Use 'S' for score tile
            if score_pos:
                self.score_tiles.append(score_pos)

    def update_enhanced_features(self, delta_time: float):
        """Update all enhanced game features."""
        # Update power-up effects
        self._update_power_up_effects(delta_time)

        # Update weapon system
        self.update_weapon_system(delta_time)

        # Update weapon message timer
        if self.weapon_message_timer > 0:
            self.weapon_message_timer -= delta_time

        # Update enemy variants
        self._update_enemy_variants()

        # Update moving obstacles
        self._update_moving_obstacles()

        # Update bullets (from parent class)
        self.update_bullets(delta_time)

    def _update_power_up_effects(self, delta_time: float):
        """Update power-up effect durations."""
        if self.shield_active:
            self.shield_duration -= delta_time
            if self.shield_duration <= 0:
                self.shield_active = False

        if self.slowmo_active:
            self.slowmo_duration -= delta_time
            if self.slowmo_duration <= 0:
                self.slowmo_active = False

        if self.magnet_active:
            self.magnet_duration -= delta_time
            if self.magnet_duration <= 0:
                self.magnet_active = False

    def _update_enemy_variants(self):
        """Update all enemy variants."""
        # Update chaser enemies
        for enemy in self.chaser_enemies[:]:
            enemy.update(self.player_pos, self.grid)
            if enemy.get_position() not in self.enemies:
                self.enemies.append(enemy.get_position())

        # Update sniper enemies
        for enemy in self.sniper_enemies:
            enemy.update_aim(self.player_pos)
            new_bullet = enemy.shoot()
            if new_bullet:
                self.bullets.append(new_bullet)

        # Update kamikaze enemies
        for enemy in self.kamikaze_enemies[:]:
            if enemy.update(self.player_pos, self.grid):
                # Explosion occurred
                self.game_over = True
                return

        # Update armed robot enemies (from parent class)
        for enemy in self.armed_enemies:
            if enemy.get_position() in self.enemies:
                enemy.update_aim(self.player_pos)
                new_bullet = enemy.shoot()
                if new_bullet:
                    self.bullets.append(new_bullet)

    def _update_moving_obstacles(self):
        """Update moving obstacles."""
        for obstacle in self.moving_obstacles:
            obstacle.update(self.grid)

    def move_player(self, direction: str) -> bool:
        """Enhanced player movement with power-up interactions."""
        if self.game_over:
            return False

        # Check if player is in slowmo
        if self.slowmo_active:
            # Reduce movement speed
            return False  # Skip movement during slowmo

        result = super().move_player(direction)

        if result:
            # Check for power-up collection
            self._check_power_up_collection()

            # Check for score tile collection
            self._check_score_tile_collection()

            # Check for magnet effect
            if self.magnet_active:
                self._apply_magnet_effect()

            # Check for weapon box collection
            self._check_weapon_box_collection()

        return result

    def _check_power_up_collection(self):
        """Check if player collected a power-up."""
        for power_up in self.power_ups[:]:
            if power_up.get_position() == self.player_pos:
                self._apply_power_up(power_up.power_type)
                self.power_ups.remove(power_up)
                # Remove from grid
                self.grid[power_up.y][power_up.x] = "."

    def _check_score_tile_collection(self):
        """Check if player collected a score tile."""
        for score_tile in self.score_tiles[:]:
            if score_tile == self.player_pos:
                self.score += 5
                self.score_tiles.remove(score_tile)
                # Remove from grid
                self.grid[score_tile[0]][score_tile[1]] = "."

    def _apply_power_up(self, power_type: PowerUpType):
        """Apply power-up effect."""
        if power_type == PowerUpType.SHIELD:
            self.shield_active = True
            self.shield_duration = 10.0  # 10 seconds
            print("Shield activated!")

        elif power_type == PowerUpType.TELEPORT:
            # Teleport to random open position
            open_positions = []
            for r in range(self.rows):
                for c in range(self.cols):
                    if self.grid[r][c] in [".", "L"]:
                        open_positions.append((r, c))

            if open_positions:
                new_pos = random.choice(open_positions)
                old_pos = self.player_pos
                self.grid[old_pos[0]][old_pos[1]] = "."
                self.grid[new_pos[0]][new_pos[1]] = "P"
                self.player_pos = new_pos
                print("Teleported!")

        elif power_type == PowerUpType.SLOWMO:
            self.slowmo_active = True
            self.slowmo_duration = 3.0  # 3 seconds
            print("Slow motion activated!")

        elif power_type == PowerUpType.MAGNET:
            self.magnet_active = True
            self.magnet_duration = 5.0  # 5 seconds
            print("Magnet activated!")

    def _apply_magnet_effect(self):
        """Apply magnet effect to collect nearby score tiles."""
        magnet_radius = 2
        for score_tile in self.score_tiles[:]:
            distance = abs(score_tile[0] - self.player_pos[0]) + \
                abs(score_tile[1] - self.player_pos[1])
            if distance <= magnet_radius:
                self.score += 5
                self.score_tiles.remove(score_tile)
                self.grid[score_tile[0]][score_tile[1]] = "."

    def _check_weapon_box_collection(self):
        """Check if player collected a weapon box."""
        for weapon_box in self.weapon_boxes[:]:
            if weapon_box == self.player_pos:
                weapon_message = self.apply_weapon_power_up()
                self.weapon_boxes.remove(weapon_box)
                self.score += 10
                # Remove from grid
                self.grid[weapon_box[0]][weapon_box[1]] = "."
                # Store message for UI display
                self.last_weapon_message = weapon_message
                self.weapon_message_timer = 1.5  # 1.5 seconds display time
                print(f"Weapon acquired: {weapon_message}")

    def get_enhanced_status(self) -> dict:
        """Get enhanced game status including new features."""
        status = self.get_game_status()
        status.update({
            "theme": self.current_theme.value,
            "power_ups_remaining": len(self.power_ups),
            "score_tiles_remaining": len(self.score_tiles),
            "shield_active": self.shield_active,
            "slowmo_active": self.slowmo_active,
            "magnet_active": self.magnet_active,
            "level_completed": self.level_completed,
            "weapon_boxes_remaining": len(self.weapon_boxes),
            "has_shield": self.has_shield,
            "weapon_type": self.weapon_type,
            "shield_timer": self.shield_timer,
            "weapon_timer": self.weapon_timer
        })
        return status

    def complete_level(self):
        """Mark level as completed and prepare for next level."""
        self.level_completed = True
        self.level_transition_time = time.time()
        self.victory = True
        self.game_over = True

    def next_level(self):
        """Advance to next level."""
        self.difficulty_level += 1
        self.level_completed = False
        self.victory = False
        self.game_over = False
        self.reset_game()
        self._generate_enhanced_maze()


class EnhancedMazeGame:
    """Enhanced maze game with all new features."""

    def __init__(self, width: int = 1000, height: int = 700):
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption(
            "Enhanced 2D Maze Game - Level System & Power-ups")

        # Game state
        self.game_state = EnhancedGameState()

        # Calculate grid position
        self.cell_size = min(60, (width - 200) //
                             max(self.game_state.rows, self.game_state.cols))
        self.grid_width = self.game_state.cols * self.cell_size
        self.grid_height = self.game_state.rows * self.cell_size
        self.grid_x = (width - self.grid_width) // 2
        self.grid_y = (height - self.grid_height) // 2

        # Load assets
        self.sprites = {}
        self.theme_backgrounds = {}
        self.power_up_sprites = {}
        self.load_enhanced_assets()

        # Colors
        self.colors = {
            "background": (20, 20, 20),
            "wall": (100, 100, 100),
            "player": (0, 255, 0),
            "enemy": (255, 0, 0),
            "weapon": (255, 255, 0),
            "exit": (0, 255, 255),
            "empty": (50, 50, 50),
            "landmark": (255, 165, 0),
            "power_up": (255, 0, 255),
            "score_tile": (255, 255, 0),
            "obstacle": (128, 128, 128),
            "text": (255, 255, 255),
            "ui_bg": (40, 40, 40),
            "shield": (0, 255, 255),
            "slowmo": (255, 0, 255),
            "magnet": (255, 255, 0)
        }

        # Game settings
        self.show_path = False
        self.use_images = True

        # Bullet system timing
        self.last_bullet_update = time.time()
        self.bullet_update_interval = 0.1

        # Fonts
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 18)
        self.large_font = pygame.font.Font(None, 36)

        # Level transition
        self.level_transition_duration = 2.0
        self.transition_start_time = 0.0

    def load_enhanced_assets(self):
        """Load enhanced assets including theme backgrounds and power-up sprites."""
        assets_dir = "assets"

        if not os.path.exists(assets_dir):
            os.makedirs(assets_dir)
            print(
                f"Created {assets_dir} directory. Please add your images there!")

        # Load basic sprites
        sprite_files = {
            "player": "Ulplayer.png",
            "enemy": "Ulenemy.png",
            "weapon": "Ulweapon.png",
            "exit": "exit.png",
            "wall": "wall.png",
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

        # Load theme backgrounds
        theme_files = {
            Theme.GALAXY: "background_space.png",
            Theme.LAVA_ZONE: "background_fantasy.png",  # Using fantasy as lava
            Theme.ICE_LAB: "background_tech.png",
            Theme.NATURE: "background_nature.png",
            Theme.TECH: "background_tech.png",
            Theme.FANTASY: "background_fantasy.png"
        }

        for theme, filename in theme_files.items():
            filepath = os.path.join(assets_dir, filename)
            if os.path.exists(filepath):
                try:
                    image = pygame.image.load(filepath)
                    scaled_image = pygame.transform.scale(
                        image, (self.width, self.height))
                    self.theme_backgrounds[theme] = scaled_image
                    print(f"Loaded {filename} for {theme.value} theme")
                except pygame.error as e:
                    print(f"Error loading {filename}: {e}")
                    self.theme_backgrounds[theme] = None
            else:
                print(f"Missing {filename} for {theme.value} theme")
                self.theme_backgrounds[theme] = None

        # Create power-up sprites (colored squares for now)
        power_up_colors = {
            PowerUpType.SHIELD: (0, 255, 255),
            PowerUpType.TELEPORT: (255, 0, 255),
            PowerUpType.SLOWMO: (255, 255, 0),
            PowerUpType.MAGNET: (255, 165, 0)
        }

        for power_type, color in power_up_colors.items():
            surface = pygame.Surface((self.cell_size, self.cell_size))
            surface.fill(color)
            self.power_up_sprites[power_type] = surface

    def handle_events(self):
        """Handle pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False

                elif event.key == pygame.K_r:
                    self.game_state.reset_game()
                    self.game_state._generate_enhanced_maze()

                elif event.key == pygame.K_n:
                    if self.game_state.level_completed:
                        self.game_state.next_level()

                elif event.key == pygame.K_p:
                    self.show_path = not self.show_path

                elif event.key == pygame.K_i:
                    self.use_images = not self.use_images
                    print(f"Using images: {self.use_images}")

                elif not self.game_state.game_over:
                    # Manual player movement
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        self.game_state.move_player("up")
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        self.game_state.move_player("down")
                    elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        self.game_state.move_player("left")
                    elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        self.game_state.move_player("right")
                    elif event.key == pygame.K_SPACE:
                        # Shoot in the direction player is facing (for regular weapon)
                        self.game_state.player_shoot_direction()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and not self.game_state.game_over:  # Left click
                    # Player shoot
                    mouse_pos = pygame.mouse.get_pos()
                    self.game_state.player_shoot(
                        mouse_pos, self.grid_x, self.grid_y, self.cell_size)

        return True

    def update_game(self):
        """Update game state."""
        if self.game_state.game_over:
            return

        current_time = time.time()
        if current_time - self.last_bullet_update >= self.bullet_update_interval:
            delta_time = current_time - self.last_bullet_update
            self.game_state.update_enhanced_features(delta_time)
            self.last_bullet_update = current_time

        # Check for level completion
        if self.game_state.victory and not self.game_state.level_completed:
            self.game_state.complete_level()
            self.transition_start_time = current_time

    def draw_enhanced_cell(self, x: int, y: int, cell: str):
        """Draw a single cell with enhanced features."""
        # Map cell types to sprites
        cell_to_sprite = {
            "P": "player",
            "E": "enemy",
            "W": "weapon",
            "X": "exit",
            "#": "wall",
            "O": "obstacle",
            "B": "weapon"  # Use weapon sprite for weapon boxes
        }

        sprite_name = cell_to_sprite.get(cell)

        if (self.use_images and sprite_name and sprite_name in self.sprites and
                self.sprites[sprite_name] is not None):
            self.screen.blit(self.sprites[sprite_name], (x, y))
        else:
            # Draw colored cells
            if cell != ".":
                color = self.colors["empty"]
                if cell == "#":
                    color = self.colors["wall"]
                elif cell == "P":
                    color = self.colors["player"]
                elif cell == "E":
                    color = self.colors["enemy"]
                elif cell == "W":
                    color = self.colors["weapon"]
                elif cell == "X":
                    color = self.colors["exit"]
                elif cell == "L":
                    color = self.colors["landmark"]
                elif cell == "O":
                    color = self.colors["obstacle"]
                elif cell == "S":
                    color = self.colors["score_tile"]
                elif cell == "B":
                    color = (255, 255, 0)  # Yellow for weapon boxes

                pygame.draw.rect(
                    self.screen, color,
                    (x, y, self.cell_size, self.cell_size)
                )

        # Draw cell border
        if cell != ".":
            border_color = (100, 100, 100)
            if cell == "L":
                border_color = (255, 140, 0)
            elif cell == "S":
                border_color = (255, 255, 0)
            elif cell == "B":
                border_color = (255, 255, 0)  # Yellow border for weapon boxes
            pygame.draw.rect(
                self.screen, border_color,
                (x, y, self.cell_size, self.cell_size), 2
            )

    def draw_power_ups(self):
        """Draw power-ups on the grid."""
        for power_up in self.game_state.power_ups:
            if not power_up.collected:
                x = self.grid_x + power_up.x * self.cell_size
                y = self.grid_y + power_up.y * self.cell_size

                if power_up.power_type in self.power_up_sprites:
                    self.screen.blit(
                        self.power_up_sprites[power_up.power_type], (x, y))
                else:
                    # Fallback color
                    color = self.colors["power_up"]
                    pygame.draw.rect(
                        self.screen, color,
                        (x, y, self.cell_size, self.cell_size)
                    )

    def draw_score_tiles(self):
        """Draw score tiles on the grid."""
        for score_tile in self.game_state.score_tiles:
            x = self.grid_x + score_tile[1] * self.cell_size
            y = self.grid_y + score_tile[0] * self.cell_size

            color = self.colors["score_tile"]
            pygame.draw.rect(
                self.screen, color,
                (x, y, self.cell_size, self.cell_size)
            )

    def draw_enhanced_grid(self):
        """Draw the enhanced maze grid."""
        grid = self.game_state.get_grid()

        # Draw grid background
        pygame.draw.rect(
            self.screen, self.colors["empty"],
            (self.grid_x, self.grid_y, self.grid_width, self.grid_height)
        )

        # Draw grid cells
        for r in range(self.game_state.rows):
            for c in range(self.game_state.cols):
                x = self.grid_x + c * self.cell_size
                y = self.grid_y + r * self.cell_size

                cell = grid[r][c]
                self.draw_enhanced_cell(x, y, cell)

        # Draw power-ups and score tiles
        self.draw_power_ups()
        self.draw_score_tiles()

    def draw_enhanced_background(self):
        """Draw theme-based background."""
        current_theme = self.game_state.current_theme

        if (current_theme in self.theme_backgrounds and
                self.theme_backgrounds[current_theme] is not None and
                self.use_images):
            self.screen.blit(self.theme_backgrounds[current_theme], (0, 0))
        else:
            self.screen.fill(self.colors["background"])

    def draw_enhanced_ui(self):
        """Draw enhanced UI with new features."""
        status = self.game_state.get_enhanced_status()

        # Draw UI panel
        panel_width = 200
        panel_height = 160
        panel_x = 10
        panel_y = 10

        ui_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(self.screen, self.colors["ui_bg"], ui_rect)
        pygame.draw.rect(self.screen, (150, 150, 150), ui_rect, 2)

        # Game status text
        y_offset = panel_y + 8
        texts = [
            f"Level: {status['difficulty_level']}",
            f"Score: {status['score']}",
            f"Weapon: {'Yes' if status['has_weapon'] else 'No'}",
            f"Enemies: {status['enemies_remaining']}",
            f"Power-ups: {status['power_ups_remaining']}",
            f"Score Tiles: {status['score_tiles_remaining']}",
            f"Weapon Boxes: {status['weapon_boxes_remaining']}",
            f"Theme: {status['theme']}"
        ]

        for text in texts:
            surface = self.small_font.render(text, True, self.colors["text"])
            self.screen.blit(surface, (panel_x + 8, y_offset))
            y_offset += 20

        # Power-up status
        if status["shield_active"]:
            shield_text = "SHIELD ACTIVE"
            shield_surface = self.small_font.render(
                shield_text, True, self.colors["shield"])
            self.screen.blit(shield_surface, (panel_x + 8, y_offset))
            y_offset += 20

        if status["slowmo_active"]:
            slowmo_text = "SLOW MOTION ACTIVE"
            slowmo_surface = self.small_font.render(
                slowmo_text, True, self.colors["slowmo"])
            self.screen.blit(slowmo_surface, (panel_x + 8, y_offset))
            y_offset += 20

        if status["magnet_active"]:
            magnet_text = "MAGNET ACTIVE"
            magnet_surface = self.small_font.render(
                magnet_text, True, self.colors["magnet"])
            self.screen.blit(magnet_surface, (panel_x + 8, y_offset))
            y_offset += 20

        # Weapon system status
        if status["weapon_type"] != "none":
            weapon_text = f"WEAPON: {status['weapon_type'].upper()}"
            if status["weapon_timer"] > 0:
                weapon_text += f" ({status['weapon_timer']:.1f}s)"
            weapon_surface = self.small_font.render(
                weapon_text, True, (255, 255, 0))
            self.screen.blit(weapon_surface, (panel_x + 8, y_offset))

        if status["has_shield"]:
            shield_text = f"SHIELD: {status['shield_timer']:.1f}s"
            shield_surface = self.small_font.render(
                shield_text, True, (0, 255, 255))
            self.screen.blit(shield_surface, (panel_x + 8, y_offset))

        # Game over message
        if status["game_over"]:
            if status["victory"]:
                if status["level_completed"]:
                    message = f"LEVEL {status['difficulty_level']} COMPLETED!"
                    color = (0, 255, 0)
                else:
                    message = "VICTORY! You escaped the maze!"
                    color = (0, 255, 0)
            else:
                message = "GAME OVER! You were defeated!"
                color = (255, 0, 0)

            # Draw message
            text_surface = self.large_font.render(message, True, color)
            text_rect = text_surface.get_rect(
                center=(self.width // 2, self.height // 2))

            # Draw background box
            bg_rect = pygame.Rect(
                text_rect.x - 20, text_rect.y - 10,
                text_rect.width + 40, text_rect.height + 20)
            pygame.draw.rect(self.screen, (0, 0, 0), bg_rect)
            pygame.draw.rect(self.screen, color, bg_rect, 3)

            self.screen.blit(text_surface, text_rect)

            # Add instructions
            if status["level_completed"]:
                instruction = "Press N for next level, R to restart, or ESC to quit"
            else:
                instruction = "Press R to restart, N for next level, or ESC to quit"

            instruction_surface = self.small_font.render(
                instruction, True, (255, 255, 255))
            instruction_rect = instruction_surface.get_rect(
                center=(self.width // 2, self.height // 2 + 50))
            self.screen.blit(instruction_surface, instruction_rect)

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
        player_bullets = self.game_state.get_player_bullets()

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
        status = self.game_state.get_enhanced_status()

        # Draw weapon notification
        if self.game_state.weapon_message_timer > 0:
            message = self.game_state.last_weapon_message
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
        if status["weapon_type"] != "none":
            weapon_text = f"WEAPON: {status['weapon_type'].upper()}"
            if status["weapon_timer"] > 0:
                weapon_text += f" ({status['weapon_timer']:.1f}s)"

            weapon_surface = self.small_font.render(
                weapon_text, True, (255, 255, 0))
            self.screen.blit(weapon_surface, (10, 200))

        # Draw shield status
        if status["has_shield"]:
            shield_text = f"SHIELD: {status['shield_timer']:.1f}s"
            shield_surface = self.small_font.render(
                shield_text, True, (0, 255, 255))
            self.screen.blit(shield_surface, (10, 220))

    def run(self):
        """Main game loop."""
        clock = pygame.time.Clock()
        running = True

        while running:
            running = self.handle_events()
            self.update_game()
            self.draw_enhanced_background()
            self.draw_enhanced_grid()
            self.draw_bullets()
            self.draw_player_bullets()
            self.draw_weapon_system_ui()
            self.draw_enhanced_ui()
            pygame.display.flip()
            clock.tick(60)

        pygame.quit()
        sys.exit()


def main():
    """Main function to run the enhanced game."""
    print("Starting Enhanced 2D Maze Game with Level System & Power-ups...")
    print("Controls: Arrow Keys/WASD, I, R, N, P, ESC")
    print("Weapon System: Left-click to shoot when weapon is equipped")
    print("Regular Weapon: Spacebar to shoot in facing direction")
    print()
    print("ENHANCED FEATURES:")
    print("- Level progression system with increasing difficulty")
    print("- Multiple themes (Galaxy, Lava Zone, Ice Lab, etc.)")
    print("- Power-ups: Shield, Teleport, Slow Motion, Magnet")
    print("- Weapon System: Shield Mode, Anti-Bullet Gun, Wall-Breaking Gun")
    print("- Mouse-based aiming and shooting controls")
    print("- Regular Weapon: Shoot bullets in facing direction")
    print("- Enemy variants: Chaser, Sniper, Kamikaze, Armed Robot")
    print("- Moving obstacles and score tiles")
    print("- Smarter maze generation with guaranteed paths")
    print("- Dynamic replay variety")
    print()

    game = EnhancedMazeGame()
    game.run()


if __name__ == "__main__":
    main()
