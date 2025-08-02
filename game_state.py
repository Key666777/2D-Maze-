from typing import List, Tuple, Optional
import random
import time
import math
from collections import deque


def bfs_pathfinding(grid: List[List[str]], start: Tuple[int, int],
                    end: Tuple[int, int]) -> Optional[List[Tuple[int, int]]]:
    """
    BFS pathfinding to check if there's a valid path between start and end.
    Returns the path if found, None if no path exists.
    """
    if start == end:
        return [start]

    rows, cols = len(grid), len(grid[0])
    visited = set()
    queue = deque([(start, [start])])

    # Directions: up, down, left, right
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    while queue:
        (r, c), path = queue.popleft()

        if (r, c) == end:
            return path

        for dr, dc in directions:
            nr, nc = r + dr, c + dc

            if (0 <= nr < rows and 0 <= nc < cols and
                (nr, nc) not in visited and
                    grid[nr][nc] in [".", "X", "L"]):  # Can move through empty, exit, or landmarks
                visited.add((nr, nc))
                queue.append(((nr, nc), path + [(nr, nc)]))

    return None


def a_star_pathfinding(grid: List[List[str]], start: Tuple[int, int],
                       end: Tuple[int, int]) -> Optional[List[Tuple[int, int]]]:
    """
    A* pathfinding for more efficient pathfinding and path quality assessment.
    Returns the path if found, None if no path exists.
    """
    if start == end:
        return [start]

    rows, cols = len(grid), len(grid[0])

    def heuristic(a: Tuple[int, int], b: Tuple[int, int]) -> float:
        """Manhattan distance heuristic."""
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def get_neighbors(pos: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Get valid neighboring positions."""
        r, c = pos
        neighbors = []
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if (0 <= nr < rows and 0 <= nc < cols and
                    grid[nr][nc] in [".", "X", "L"]):
                neighbors.append((nr, nc))

        return neighbors

    # Priority queue using list (for simplicity)
    open_set = [(0, start)]
    came_from = {}
    g_score = {start: 0}
    f_score = {start: heuristic(start, end)}

    while open_set:
        open_set.sort(key=lambda x: x[0])
        current_f, current = open_set.pop(0)

        if current == end:
            # Reconstruct path
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start)
            path.reverse()
            return path

        for neighbor in get_neighbors(current):
            tentative_g = g_score[current] + 1

            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score[neighbor] = tentative_g + heuristic(neighbor, end)

                if neighbor not in [item[1] for item in open_set]:
                    open_set.append((f_score[neighbor], neighbor))

    return None


class Bullet:
    """Represents a bullet fired by an armed robot enemy."""

    def __init__(self, x: float, y: float, direction: float, speed: float = 0.28):
        self.x = x
        self.y = y
        self.direction = direction  # Angle in radians
        self.speed = speed
        self.last_move_time = time.time()
        self.active = True
        self.color = (255, 0, 0)  # Default red color for enemy bullets

    def update(self, delta_time: float):
        """Update bullet position based on direction and speed."""
        current_time = time.time()
        if current_time - self.last_move_time >= 0.03:  # Update every 0.03 seconds for smoother movement
            # Calculate movement based on direction angle
            dx = math.cos(self.direction) * self.speed
            dy = math.sin(self.direction) * self.speed

            self.x += dx
            self.y += dy

            self.last_move_time = current_time

    def get_position(self) -> Tuple[float, float]:
        """Get current bullet position."""
        return (self.x, self.y)

    def get_grid_position(self) -> Tuple[int, int]:
        """Get bullet position in grid coordinates."""
        return (int(self.y), int(self.x))

    def is_out_of_bounds(self, rows: int, cols: int) -> bool:
        """Check if bullet is out of grid bounds."""
        return (self.x < 0 or self.x >= cols or
                self.y < 0 or self.y >= rows)

    def collides_with_wall(self, grid: List[List[str]]) -> bool:
        """Check if bullet collides with a wall."""
        grid_x, grid_y = self.get_grid_position()
        if (0 <= grid_y < len(grid) and
                0 <= grid_x < len(grid[0])):
            return grid[grid_y][grid_x] == "#"
        return False


class ArmedRobotEnemy:
    """Represents an armed robot enemy with aiming and shooting capabilities."""

    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        # Base shoot interval (will be doubled after each shot)
        self.base_shoot_interval = 0.7
        self.shoot_interval = self.base_shoot_interval
        self.last_shot_time = time.time()
        self.aim_angle = 0.0  # Current aim angle in radians
        self.rotation_speed = 0.1  # Radians per update

    def calculate_aim_angle(self, player_pos: Tuple[int, int]) -> float:
        """Calculate angle to aim at player."""
        dx = player_pos[1] - self.x  # Player x - enemy x
        dy = player_pos[0] - self.y  # Player y - enemy y

        if dx == 0 and dy == 0:
            return self.aim_angle  # No change if player is at same position

        angle = math.atan2(dy, dx)
        return angle

    def update_aim(self, player_pos: Tuple[int, int]):
        """Update aim angle towards player."""
        target_angle = self.calculate_aim_angle(player_pos)

        # Smoothly rotate towards target angle
        angle_diff = target_angle - self.aim_angle

        # Normalize angle difference to [-π, π]
        while angle_diff > math.pi:
            angle_diff -= 2 * math.pi
        while angle_diff < -math.pi:
            angle_diff += 2 * math.pi

        # Smooth rotation
        if abs(angle_diff) > self.rotation_speed:
            if angle_diff > 0:
                self.aim_angle += self.rotation_speed
            else:
                self.aim_angle -= self.rotation_speed
        else:
            self.aim_angle = target_angle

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
            # Start bullet from enemy position with 40% slower speed (total 61% slower than original)
            return Bullet(self.x + 0.5, self.y + 0.5, self.aim_angle, speed=0.1092)
        return None

    def get_position(self) -> Tuple[int, int]:
        """Get enemy position."""
        return (self.y, self.x)  # Return as (row, col) for grid compatibility

    def get_aim_angle(self) -> float:
        """Get current aim angle in radians."""
        return self.aim_angle


class GameState:
    """
    Manages the game state including maze, player position, weapons, and game logic.
    """

    # Changed default to 9x9
    def __init__(self, maze_size: Tuple[int, int] = (9, 9), difficulty_level: int = 1):
        """
        Initialize the game state.

        Args:
            maze_size: Tuple of (rows, cols) for the maze
            difficulty_level: Current difficulty level
        """
        self.rows, self.cols = maze_size
        self.difficulty_level = difficulty_level
        self.grid = []
        self.player_pos = (1, 1)
        self.exit_pos = None
        self.weapons = []
        self.enemies = []
        self.landmarks = []
        self.bullets = []
        self.armed_enemies = []
        self.weapon_boxes = []
        self.game_over = False
        self.victory = False
        self.score = 0
        self.has_weapon = False
        self.player_facing_direction = "right"  # Track player's facing direction
        self.player_bullets = []  # Bullets fired by player with regular weapon
        self.last_player_shot = 0  # Timer for player shooting cooldown
        self.player_shot_cooldown = 0.3  # Cooldown between shots (seconds)

        # Weapon system attributes
        self.has_shield = False
        self.weapon_type = "none"  # "none", "gun_bullet", "gun_wall"
        self.shield_timer = 0
        self.weapon_timer = 0

        self._generate_maze()

    def _generate_maze(self):
        """Generate a solvable maze with improved variety and visual landmarks."""
        max_attempts = 10
        for attempt in range(max_attempts):
            if self._try_generate_maze():
                print(f"Maze generated successfully on attempt {attempt + 1}")
                return
            print(f"Maze generation attempt {attempt + 1} failed, retrying...")

        # Fallback: generate simple maze if all attempts fail
        print("All maze generation attempts failed, using fallback maze")
        self._generate_fallback_maze()

    def _try_generate_maze(self) -> bool:
        """Try to generate a maze with all features. Returns True if successful."""
        max_attempts = 10  # Limit attempts to prevent infinite loops

        for attempt in range(max_attempts):
            # Initialize empty grid
            self.grid = [["." for _ in range(self.cols)]
                         for _ in range(self.rows)]

            # Ensure player starts in a safe position with clear paths
            self._ensure_player_start_area()

            # Place exit in center portion of grid (not on edges)
            if not self._place_exit_safely():
                continue

            # Verify initial path exists
            if not self._verify_solvability():
                continue

            # Generate walls with improved algorithm
            if not self._generate_walls_improved():
                continue

            # Verify path still exists after walls
            if not self._verify_solvability():
                continue

            # Add visual landmarks
            self._add_visual_landmarks()

            # Place weapons with better distribution
            if not self._place_weapons_improved():
                continue

            # Place weapon boxes
            self._place_weapon_boxes()

            # Place enemies with better distribution
            if not self._place_enemies_improved():
                continue

            # Final comprehensive pathfinding checks
            if not self._verify_solvability():
                continue

            if not self._verify_path_quality():
                continue

            # All checks passed
            return True

        # If all attempts failed, generate fallback maze
        print(
            f"Failed to generate valid maze after {max_attempts} attempts, using fallback")
        self._generate_fallback_maze()
        return True

    def _ensure_player_start_area(self):
        """Ensure player starts in a safe area with clear paths."""
        # Place player at (1, 1) and ensure surrounding area is clear
        self.player_pos = (1, 1)
        self.grid[self.player_pos[0]][self.player_pos[1]] = "P"

        # Clear a 3x3 area around player (minimum corridor width)
        for r in range(max(0, self.player_pos[0] - 1), min(self.rows, self.player_pos[0] + 2)):
            for c in range(max(0, self.player_pos[1] - 1), min(self.cols, self.player_pos[1] + 2)):
                if self.grid[r][c] == ".":
                    # Keep this area clear for player movement
                    pass

    def _place_exit_safely(self) -> bool:
        """Place exit in center portion of grid, not on edges."""
        # Calculate center area bounds
        center_start_r = self.rows // 4
        center_end_r = (self.rows * 3) // 4
        center_start_c = self.cols // 4
        center_end_c = (self.cols * 3) // 4

        # Try to place exit in center area
        attempts = 0
        while attempts < 50:
            # Ensure valid range for random selection
            if center_start_r >= center_end_r:
                exit_r = center_start_r
            else:
                exit_r = random.randint(center_start_r, center_end_r)

            if center_start_c >= center_end_c:
                exit_c = center_start_c
            else:
                exit_c = random.randint(center_start_c, center_end_c)

            # Ensure exit is not too close to player
            player_distance = abs(
                exit_r - self.player_pos[0]) + abs(exit_c - self.player_pos[1])
            if player_distance >= 3 and self.grid[exit_r][exit_c] == ".":
                self.grid[exit_r][exit_c] = "X"
                self.exit_pos = (exit_r, exit_c)
                return True
            attempts += 1

        # Fallback: place in bottom-right area but not at edge
        exit_r = max(2, self.rows - 3)
        exit_c = max(2, self.cols - 3)
        self.grid[exit_r][exit_c] = "X"
        self.exit_pos = (exit_r, exit_c)
        return True

    def _generate_walls_improved(self) -> bool:
        """Generate walls with improved variety and flow."""
        # Calculate wall density based on difficulty (more conservative for higher levels)
        base_wall_count = (self.rows + self.cols) // 4  # Reduced from 3 to 4
        # More conservative scaling for higher levels
        wall_density_multiplier = 1.5 + \
            (self.difficulty_level * 0.3)  # Reduced scaling
        target_wall_count = int(base_wall_count * wall_density_multiplier)

        # Create different wall patterns with better corridor design
        wall_patterns = self._create_improved_wall_patterns()

        placed_walls = 0
        max_attempts = 1500  # Reduced attempts for better performance

        # Phase 1: Place structural walls (corridors, rooms) - 60% of target
        for pattern in wall_patterns:
            if placed_walls >= target_wall_count * 0.6:
                break

            for _ in range(max_attempts // len(wall_patterns)):
                if self._try_place_wall_pattern_improved(pattern):
                    placed_walls += len(pattern)
                    if placed_walls >= target_wall_count * 0.6:
                        break

        # Phase 2: Add strategic walls for challenge
        while placed_walls < target_wall_count and max_attempts > 0:
            max_attempts -= 1

            # Try to place individual walls with better placement logic
            if self._try_place_single_wall_improved():
                placed_walls += 1

        print(
            f"Generated maze with {placed_walls} walls (target: {target_wall_count})")
        return placed_walls >= target_wall_count * 0.4  # Accept if at least 40% of target

    def _create_wall_patterns(self) -> List[List[Tuple[int, int]]]:
        """Create various wall patterns for maze variety."""
        patterns = []

        # Corridor patterns
        for _ in range(3):
            length = random.randint(3, 6)
            if random.choice([True, False]):  # Horizontal corridor
                min_start_r = 1
                max_start_r = self.rows - length - 1
                min_start_c = 1
                max_start_c = self.cols - 2
                if max_start_r >= min_start_r and max_start_c >= min_start_c:
                    start_r = random.randint(min_start_r, max_start_r)
                    start_c = random.randint(min_start_c, max_start_c)
                    pattern = [(start_r + i, start_c) for i in range(length)]
                    patterns.append(pattern)
            else:  # Vertical corridor
                min_start_r = 1
                max_start_r = self.rows - 2
                min_start_c = 1
                max_start_c = self.cols - length - 1
                if max_start_r >= min_start_r and max_start_c >= min_start_c:
                    start_r = random.randint(min_start_r, max_start_r)
                    start_c = random.randint(min_start_c, max_start_c)
                    pattern = [(start_r, start_c + i) for i in range(length)]
                    patterns.append(pattern)

        # Room patterns (small open areas) - only if grid is large enough
        if self.rows >= 5 and self.cols >= 5:
            for _ in range(2):
                room_size = random.randint(2, 4)
                min_start_r = 1
                max_start_r = self.rows - room_size - 1
                min_start_c = 1
                max_start_c = self.cols - room_size - 1
                if max_start_r >= min_start_r and max_start_c >= min_start_c:
                    start_r = random.randint(min_start_r, max_start_r)
                    start_c = random.randint(min_start_c, max_start_c)
                    pattern = []
                    for r in range(room_size):
                        for c in range(room_size):
                            if random.random() < 0.7:  # 70% chance for wall in room
                                pattern.append((start_r + r, start_c + c))
                    patterns.append(pattern)

        # Branch patterns (dead ends)
        for _ in range(4):
            length = random.randint(2, 4)
            min_start_r = 1
            max_start_r = self.rows - length - 1
            min_start_c = 1
            max_start_c = self.cols - 2
            if max_start_r >= min_start_r and max_start_c >= min_start_c:
                start_r = random.randint(min_start_r, max_start_r)
                start_c = random.randint(min_start_c, max_start_c)
                pattern = [(start_r + i, start_c) for i in range(length)]
                patterns.append(pattern)

        return patterns

    def _create_improved_wall_patterns(self) -> List[List[Tuple[int, int]]]:
        """Create improved wall patterns with better corridor design."""
        patterns = []

        # Create horizontal corridors with proper bounds checking
        for _ in range(2):
            max_length = min(6, self.cols - 4)
            if max_length >= 3:
                length = random.randint(3, max_length)
                start_r = 2
                min_start_c = 2
                max_start_c = self.cols - length - 2
                if max_start_c >= min_start_c:
                    start_c = random.randint(min_start_c, max_start_c)
                    pattern = [(start_r, start_c + i) for i in range(length)]
                    patterns.append(pattern)

        # Create vertical corridors with proper bounds checking
        for _ in range(2):
            max_length = min(6, self.rows - 4)
            if max_length >= 3:
                length = random.randint(3, max_length)
                start_c = 2
                min_start_r = 2
                max_start_r = self.rows - length - 2
                if max_start_r >= min_start_r:
                    start_r = random.randint(min_start_r, max_start_r)
                    pattern = [(start_r + i, start_c) for i in range(length)]
                    patterns.append(pattern)

        # Create small rooms (2x2 to 3x3) - only if grid is large enough
        if self.rows >= 6 and self.cols >= 6:
            for _ in range(2):
                room_size = random.randint(2, 3)
                min_start_r = 2
                max_start_r = self.rows - room_size - 2
                min_start_c = 2
                max_start_c = self.cols - room_size - 2
                if max_start_r >= min_start_r and max_start_c >= min_start_c:
                    start_r = random.randint(min_start_r, max_start_r)
                    start_c = random.randint(min_start_c, max_start_c)
                    pattern = []
                    for r in range(room_size):
                        for c in range(room_size):
                            if random.random() < 0.6:  # 60% chance for wall in room
                                pattern.append((start_r + r, start_c + c))
                    if pattern:  # Only add if pattern has walls
                        patterns.append(pattern)

        # Create strategic barriers (not blocking main path) - only if grid is large enough
        if self.rows >= 7 and self.cols >= 7:
            for _ in range(3):
                length = random.randint(2, 4)
                if random.choice([True, False]):  # Horizontal barrier
                    min_start_r = 3
                    max_start_r = self.rows - 4
                    min_start_c = 3
                    max_start_c = self.cols - length - 3
                    if max_start_r >= min_start_r and max_start_c >= min_start_c:
                        start_r = random.randint(min_start_r, max_start_r)
                        start_c = random.randint(min_start_c, max_start_c)
                        pattern = [(start_r, start_c + i)
                                   for i in range(length)]
                        patterns.append(pattern)
                else:  # Vertical barrier
                    min_start_r = 3
                    max_start_r = self.rows - length - 3
                    min_start_c = 3
                    max_start_c = self.cols - 4
                    if max_start_r >= min_start_r and max_start_c >= min_start_c:
                        start_r = random.randint(min_start_r, max_start_r)
                        start_c = random.randint(min_start_c, max_start_c)
                        pattern = [(start_r + i, start_c)
                                   for i in range(length)]
                        patterns.append(pattern)

        return patterns

    def _try_place_wall_pattern_improved(self, pattern: List[Tuple[int, int]]) -> bool:
        """Try to place a wall pattern with improved logic."""
        # Check if all positions are available and not near player
        for r, c in pattern:
            # Adjust bounds for small grids
            min_bound = 1 if self.rows <= 4 or self.cols <= 4 else 2
            if not (min_bound <= r < self.rows - min_bound and min_bound <= c < self.cols - min_bound):
                return False
            if self.grid[r][c] != ".":
                return False

            # Check distance from player (avoid blocking player area)
            player_distance = abs(
                r - self.player_pos[0]) + abs(c - self.player_pos[1])
            if player_distance <= 2:
                return False

            # Check distance from exit (avoid blocking exit area)
            if self.exit_pos:
                exit_distance = abs(
                    r - self.exit_pos[0]) + abs(c - self.exit_pos[1])
                if exit_distance <= 1:
                    return False

        # Temporarily place walls
        for r, c in pattern:
            self.grid[r][c] = "#"

        # Check if path still exists and quality is good
        if self._verify_solvability() and self._verify_path_quality():
            return True
        else:
            # Remove walls if path is blocked or quality is poor
            for r, c in pattern:
                self.grid[r][c] = "."
            return False

    def _try_place_single_wall_improved(self) -> bool:
        """Try to place a single wall with improved placement logic."""
        # Ensure we have valid range for random selection
        if self.rows <= 4 or self.cols <= 4:
            r = random.randint(1, self.rows - 2)
            c = random.randint(1, self.cols - 2)
        else:
            r = random.randint(2, self.rows - 3)
            c = random.randint(2, self.cols - 3)

        if self.grid[r][c] != ".":
            return False

        # Check distance from player and exit
        player_distance = abs(
            r - self.player_pos[0]) + abs(c - self.player_pos[1])
        if player_distance <= 2:
            return False

        if self.exit_pos:
            exit_distance = abs(
                r - self.exit_pos[0]) + abs(c - self.exit_pos[1])
            if exit_distance <= 2:
                return False

        # Temporarily place wall
        self.grid[r][c] = "#"

        # Check if path still exists and quality is good
        if self._verify_solvability() and self._verify_path_quality():
            return True
        else:
            # Remove wall if path is blocked or quality is poor
            self.grid[r][c] = "."
            return False

    def _try_place_wall_pattern(self, pattern: List[Tuple[int, int]]) -> bool:
        """Try to place a wall pattern if it doesn't block the path."""
        # Check if all positions are available
        for r, c in pattern:
            if not (1 <= r < self.rows - 1 and 1 <= c < self.cols - 1):
                return False
            if self.grid[r][c] != ".":
                return False

        # Temporarily place walls
        for r, c in pattern:
            self.grid[r][c] = "#"

        # Check if path still exists
        if self._verify_solvability():
            return True
        else:
            # Remove walls if path is blocked
            for r, c in pattern:
                self.grid[r][c] = "."
            return False

    def _try_place_single_wall(self) -> bool:
        """Try to place a single wall without blocking the path."""
        r = random.randint(1, self.rows - 2)
        c = random.randint(1, self.cols - 2)

        if self.grid[r][c] != ".":
            return False

        # Temporarily place wall
        self.grid[r][c] = "#"

        # Check if path still exists
        if self._verify_solvability():
            return True
        else:
            # Remove wall if path is blocked
            self.grid[r][c] = "."
            return False

    def _add_visual_landmarks(self):
        """Add visual landmarks to help with navigation."""
        self.landmarks = []
        num_landmarks = max(2, (self.rows + self.cols) // 6)

        for _ in range(num_landmarks):
            attempts = 0
            while attempts < 50:
                r = random.randint(1, self.rows - 2)
                c = random.randint(1, self.cols - 2)

                if self.grid[r][c] == ".":
                    self.grid[r][c] = "L"  # Landmark
                    self.landmarks.append((r, c))
                    break
                attempts += 1

    def _place_weapons_improved(self) -> bool:
        """Place weapons with better distribution and spacing."""
        self.weapons = []
        # Scale weapon count more conservatively
        num_weapons = max(1, (self.rows + self.cols) // 10)

        for _ in range(num_weapons):
            weapon_pos = self._place_element_improved("W", min_distance=3)
            if weapon_pos:
                self.weapons.append(weapon_pos)
            else:
                # If we can't place all weapons, that's okay
                break

        return len(self.weapons) >= 1  # At least one weapon

    def _place_enemies_improved(self) -> bool:
        """Place enemies with better distribution and spacing."""
        self.enemies = []
        self.armed_enemies = []

        # Scale enemy count more conservatively
        base_enemy_count = max(1, (self.rows + self.cols) // 8)
        num_enemies = base_enemy_count + (self.difficulty_level - 1)

        # Cap enemy count to prevent overcrowding
        max_enemies = min(6, (self.rows + self.cols) // 6)
        num_enemies = min(num_enemies, max_enemies)

        for _ in range(num_enemies):
            enemy_pos = self._place_element_improved("E", min_distance=4)
            if enemy_pos:
                self.enemies.append(enemy_pos)
                # Create armed robot enemy
                enemy = ArmedRobotEnemy(
                    enemy_pos[1], enemy_pos[0])  # (col, row)
                self.armed_enemies.append(enemy)
            else:
                # If we can't place all enemies, that's okay
                break

        return len(self.enemies) >= 1  # At least one enemy

    def _verify_solvability(self) -> bool:
        """Verify that the maze is solvable using A* pathfinding."""
        if not self.exit_pos:
            return False
        path = a_star_pathfinding(self.grid, self.player_pos, self.exit_pos)
        return path is not None

    def _verify_path_quality(self) -> bool:
        """Verify that the path is of reasonable quality (not too long or convoluted)."""
        if not self.exit_pos:
            return False

        path = a_star_pathfinding(self.grid, self.player_pos, self.exit_pos)
        if not path:
            return False

        # Check if path is reasonable length (not too long)
        max_reasonable_length = (self.rows + self.cols) * 2
        if len(path) > max_reasonable_length:
            return False

        # Check if exit is accessible (not completely surrounded)
        exit_r, exit_c = self.exit_pos
        accessible_neighbors = 0
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = exit_r + dr, exit_c + dc
            if (0 <= nr < self.rows and 0 <= nc < self.cols and
                    self.grid[nr][nc] in [".", "P", "W", "E", "L"]):
                accessible_neighbors += 1

        # Exit should have at least 2 accessible neighbors
        return accessible_neighbors >= 2

    def _ensure_valid_path_after_placement(self, element_pos: Tuple[int, int], element_type: str) -> bool:
        """Ensure that placing an element doesn't block the path completely."""
        # Temporarily place the element
        original_value = self.grid[element_pos[0]][element_pos[1]]
        self.grid[element_pos[0]][element_pos[1]] = element_type

        # Check if path still exists
        path_exists = self._verify_solvability()

        # Restore original value
        self.grid[element_pos[0]][element_pos[1]] = original_value

        return path_exists

    def _generate_fallback_maze(self):
        """Generate a simple fallback maze if all else fails."""
        self.grid = [["." for _ in range(self.cols)] for _ in range(self.rows)]

        # Place player and exit
        self.grid[self.player_pos[0]][self.player_pos[1]] = "P"
        exit_r, exit_c = self.rows - 2, self.cols - 2
        self.grid[exit_r][exit_c] = "X"
        self.exit_pos = (exit_r, exit_c)

        # Add minimal walls
        for _ in range(5):
            r = random.randint(1, self.rows - 2)
            c = random.randint(1, self.cols - 2)
            if self.grid[r][c] == ".":
                self.grid[r][c] = "#"

        # Place basic elements
        self._place_element("W")
        self._place_element("E")

        # Create basic enemy
        enemy_pos = self._place_element("E")
        if enemy_pos:
            enemy = ArmedRobotEnemy(enemy_pos[1], enemy_pos[0])
            self.armed_enemies.append(enemy)

    def _place_element_improved(self, element: str, min_distance: int = 2) -> Optional[Tuple[int, int]]:
        """Place an element with improved spacing and distribution."""
        attempts = 0
        while attempts < 100:
            # Ensure we have valid range for random selection
            if self.rows <= 4 or self.cols <= 4:
                r = random.randint(1, self.rows - 2)
                c = random.randint(1, self.cols - 2)
            else:
                r = random.randint(2, self.rows - 3)
                c = random.randint(2, self.cols - 3)

            if self.grid[r][c] == ".":
                # Check distance from player
                player_distance = abs(
                    r - self.player_pos[0]) + abs(c - self.player_pos[1])
                if player_distance < min_distance:
                    attempts += 1
                    continue

                # Check distance from exit
                if self.exit_pos:
                    exit_distance = abs(
                        r - self.exit_pos[0]) + abs(c - self.exit_pos[1])
                    if exit_distance < min_distance:
                        attempts += 1
                        continue

                # Check distance from other elements of the same type
                too_close = False
                if element == "W":
                    for weapon_pos in self.weapons:
                        weapon_distance = abs(
                            r - weapon_pos[0]) + abs(c - weapon_pos[1])
                        if weapon_distance < 3:
                            too_close = True
                            break
                elif element == "E":
                    for enemy_pos in self.enemies:
                        enemy_distance = abs(
                            r - enemy_pos[0]) + abs(c - enemy_pos[1])
                        if enemy_distance < 4:
                            too_close = True
                            break

                if too_close:
                    attempts += 1
                    continue

                # Check if placing this element would block the path
                if not self._ensure_valid_path_after_placement((r, c), element):
                    attempts += 1
                    continue

                # Place the element
                self.grid[r][c] = element
                if element == "W":
                    self.weapons.append((r, c))
                elif element == "E":
                    self.enemies.append((r, c))
                return (r, c)
            attempts += 1
        return None

    def _place_element(self, element: str) -> Optional[Tuple[int, int]]:
        """Place an element (weapon/enemy) in a random empty position."""
        attempts = 0
        while attempts < 50:
            r = random.randint(1, self.rows - 2)
            c = random.randint(1, self.cols - 2)

            if self.grid[r][c] == ".":
                self.grid[r][c] = element
                if element == "W":
                    self.weapons.append((r, c))
                elif element == "E":
                    self.enemies.append((r, c))
                return (r, c)
            attempts += 1
        return None

    def _place_weapon_boxes(self):
        """Place weapon boxes in the maze."""
        self.weapon_boxes = []
        num_weapon_boxes = random.randint(2, 4)  # 2-4 weapon boxes per level

        for _ in range(num_weapon_boxes):
            weapon_pos = self._place_element_improved(
                "B", min_distance=3)  # Use 'B' for weapon box
            if weapon_pos:
                self.weapon_boxes.append(weapon_pos)
            else:
                break

    def apply_weapon_power_up(self):
        """Apply a random weapon power-up when player touches weapon box."""
        import random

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

        # Update player bullets
        for bullet in self.player_bullets[:]:
            bullet.update(delta_time)

            # Check if bullet is out of bounds
            if bullet.is_out_of_bounds(self.rows, self.cols):
                self.player_bullets.remove(bullet)
                continue

            # Check bullet collisions based on weapon type
            bullet_pos = bullet.get_position()
            bullet_grid_pos = bullet.get_grid_position()

            if self.weapon_type == "gun_bullet":
                # Anti-bullet gun: destroy enemy bullets and enemies
                for enemy_bullet in self.bullets[:]:
                    enemy_bullet_pos = enemy_bullet.get_position()
                    distance = math.sqrt((bullet_pos[0] - enemy_bullet_pos[0])**2 +
                                         (bullet_pos[1] - enemy_bullet_pos[1])**2)
                    if distance < 0.5:
                        self.bullets.remove(enemy_bullet)
                        self.player_bullets.remove(bullet)
                        break

                # Check enemy collisions
                for enemy_pos in self.enemies[:]:
                    enemy_x, enemy_y = enemy_pos[1], enemy_pos[0]
                    distance = math.sqrt((bullet_pos[0] - enemy_x - 0.5)**2 +
                                         (bullet_pos[1] - enemy_y - 0.5)**2)
                    if distance < 0.5:
                        self.enemies.remove(enemy_pos)
                        self.grid[enemy_pos[0]][enemy_pos[1]] = "."
                        self.player_bullets.remove(bullet)
                        self.score += 15
                        break

            elif self.weapon_type == "gun_wall":
                # Wall-breaking gun: destroy walls only
                if (0 <= bullet_grid_pos[0] < self.rows and
                        0 <= bullet_grid_pos[1] < self.cols):
                    if self.grid[bullet_grid_pos[0]][bullet_grid_pos[1]] == "#":
                        self.grid[bullet_grid_pos[0]][bullet_grid_pos[1]] = "."
                        self.player_bullets.remove(bullet)
                        self.score += 5
                        continue

    def can_player_shoot(self) -> bool:
        """Check if player can shoot (has weapon and cooldown is ready)."""
        return (self.has_weapon and
                time.time() - self.last_player_shot >= self.player_shot_cooldown)

    def player_shoot_direction(self) -> bool:
        """
        Player shoots a bullet in the direction they're facing.
        Only works if player has a regular weapon (not weapon system).

        Returns:
            True if shot was fired, False otherwise
        """
        if not self.can_player_shoot():
            return False

        # Convert facing direction to angle
        direction_angles = {
            "up": -math.pi/2,      # 270 degrees
            "down": math.pi/2,     # 90 degrees
            "left": math.pi,        # 180 degrees
            "right": 0             # 0 degrees
        }

        if self.player_facing_direction not in direction_angles:
            return False

        angle = direction_angles[self.player_facing_direction]

        # Create bullet at player position
        bullet = Bullet(
            self.player_pos[1] + 0.5,  # x (column)
            self.player_pos[0] + 0.5,  # y (row)
            angle,
            speed=0.4  # Regular weapon bullet speed
        )
        bullet.color = (255, 255, 0)  # Yellow color for regular weapon bullets

        self.player_bullets.append(bullet)
        self.last_player_shot = time.time()

        return True

    def player_shoot(self, mouse_pos: Tuple[int, int], grid_x: int, grid_y: int, cell_size: int):
        """Player shoots a bullet towards mouse position."""
        if not self.can_player_shoot():
            return

        # Calculate angle to mouse position
        player_x = self.player_pos[1] * cell_size + cell_size // 2 + grid_x
        player_y = self.player_pos[0] * cell_size + cell_size // 2 + grid_y

        mouse_x, mouse_y = mouse_pos

        # Calculate angle
        dx = mouse_x - player_x
        dy = mouse_y - player_y
        angle = math.atan2(dy, dx)

        # Create bullet at player position
        bullet = Bullet(self.player_pos[1] + 0.5,
                        self.player_pos[0] + 0.5, angle, speed=0.4)

        # Set bullet color based on weapon type
        if self.weapon_type == "gun_bullet":
            bullet.color = (0, 0, 255)  # Blue
        elif self.weapon_type == "gun_wall":
            bullet.color = (255, 165, 0)  # Orange

        self.player_bullets.append(bullet)
        self.last_player_shot = time.time()

    def get_player_bullets(self) -> List[Bullet]:
        """Get all active player bullets."""
        return self.player_bullets

    def update_bullets(self, delta_time: float):
        """Update all bullets and handle collisions."""
        # Update enemy bullets
        for bullet in self.bullets[:]:
            bullet.update(delta_time)

            # Check if bullet is out of bounds
            if bullet.is_out_of_bounds(self.rows, self.cols):
                self.bullets.remove(bullet)
                continue

            # Check if bullet hits player
            bullet_pos = bullet.get_position()
            # Convert to (x, y)
            player_x, player_y = self.player_pos[1], self.player_pos[0]

            # Check collision with player (using small radius)
            distance = math.sqrt((bullet_pos[0] - player_x - 0.5)**2 +
                                 (bullet_pos[1] - player_y - 0.5)**2)
            if distance < 0.5:  # Collision radius
                # Check if player has shield active
                if self.has_shield:
                    # Shield blocks the bullet
                    self.bullets.remove(bullet)
                    continue
                else:
                    # Player is hit
                    self.game_over = True
                    self.bullets.remove(bullet)
                    return

            # Check if bullet hits a wall (grid bounds checking)
            bullet_grid_pos = bullet.get_grid_position()
            if (0 <= bullet_grid_pos[0] < self.rows and
                    0 <= bullet_grid_pos[1] < self.cols):
                if self.grid[bullet_grid_pos[0]][bullet_grid_pos[1]] == "#":
                    # Don't remove bullets when they hit walls - let them continue
                    continue

        # Update player bullets
        for bullet in self.player_bullets[:]:
            bullet.update(delta_time)

            # Check if bullet is out of bounds
            if bullet.is_out_of_bounds(self.rows, self.cols):
                self.player_bullets.remove(bullet)
                continue

            # Check if bullet hits enemies
            bullet_pos = bullet.get_position()
            for enemy_pos in self.enemies[:]:
                enemy_x, enemy_y = enemy_pos[1], enemy_pos[0]
                distance = math.sqrt((bullet_pos[0] - enemy_x - 0.5)**2 +
                                     (bullet_pos[1] - enemy_y - 0.5)**2)
                if distance < 0.5:  # Collision radius
                    # Defeat enemy
                    self.enemies.remove(enemy_pos)
                    self.grid[enemy_pos[0]][enemy_pos[1]] = "."
                    self.score += 10
                    self.player_bullets.remove(bullet)
                    break

            # Check if bullet hits a wall
            bullet_grid_pos = bullet.get_grid_position()
            if (0 <= bullet_grid_pos[0] < self.rows and
                    0 <= bullet_grid_pos[1] < self.cols):
                if self.grid[bullet_grid_pos[0]][bullet_grid_pos[1]] == "#":
                    # Remove bullet when it hits a wall
                    self.player_bullets.remove(bullet)
                    continue

        # Update enemy aiming and shooting
        for enemy in self.armed_enemies:
            if enemy.get_position() in self.enemies:  # Only shoot if enemy still exists
                # Update aim towards player
                enemy.update_aim(self.player_pos)

                # Shoot if ready
                new_bullet = enemy.shoot()
                if new_bullet:
                    self.bullets.append(new_bullet)

    def get_bullets(self) -> List[Bullet]:
        """Get all active bullets."""
        return self.bullets

    def get_armed_enemies(self) -> List[ArmedRobotEnemy]:
        """Get all armed enemy objects."""
        return self.armed_enemies

    def move_player(self, direction: str) -> bool:
        """
        Move the player in the specified direction.

        Args:
            direction: "up", "down", "left", "right"

        Returns:
            True if move was successful, False otherwise
        """
        if self.game_over:
            return False

        # Update player's facing direction
        self.player_facing_direction = direction

        r, c = self.player_pos
        new_r, new_c = r, c

        if direction == "up":
            new_r = r - 1
        elif direction == "down":
            new_r = r + 1
        elif direction == "left":
            new_c = c - 1
        elif direction == "right":
            new_c = c + 1
        else:
            return False

        # Check bounds - prevent movement outside grid boundaries
        if (new_r < 0 or new_r >= self.rows or
                new_c < 0 or new_c >= self.cols):
            # Player cannot move outside grid - just return False
            return False

        # Check if new position is a wall
        if self.grid[new_r][new_c] == "#":
            return False

        # Handle different cell types
        cell_content = self.grid[new_r][new_c]

        if cell_content == "E":
            if self.has_weapon:
                # Defeat enemy
                self.grid[new_r][new_c] = "."
                self.enemies.remove((new_r, new_c))
                self.score += 10
                self._move_player_to_position(new_r, new_c)
                return True
            else:
                # Game over - player defeated
                self.game_over = True
                return False

        elif cell_content == "W":
            # Pick up weapon - gives shooting ability
            self.has_weapon = True
            self.weapons.remove((new_r, new_c))
            self.score += 5
            self._move_player_to_position(new_r, new_c)
            return True

        elif cell_content == "B":
            # Pick up weapon box
            weapon_message = self.apply_weapon_power_up()
            self.weapon_boxes.remove((new_r, new_c))
            self.score += 10
            self._move_player_to_position(new_r, new_c)
            # Return the message for UI display
            return True

        elif cell_content == "X":
            # Victory!
            self.victory = True
            self.game_over = True
            self.score += 50
            self._move_player_to_position(new_r, new_c)
            return True

        elif cell_content == "." or cell_content == "L":
            # Empty space or landmark
            self._move_player_to_position(new_r, new_c)
            return True

        return False

    def _move_player_to_position(self, new_r: int, new_c: int):
        """Helper method to move player to new position."""
        old_r, old_c = self.player_pos
        self.grid[old_r][old_c] = "."
        self.grid[new_r][new_c] = "P"
        self.player_pos = (new_r, new_c)

    def get_grid(self) -> List[List[str]]:
        """Get a copy of the current grid."""
        return [row[:] for row in self.grid]

    def get_game_status(self) -> dict:
        """Get current game status."""
        return {
            "game_over": self.game_over,
            "victory": self.victory,
            "score": self.score,
            "has_weapon": self.has_weapon,
            "player_facing_direction": self.player_facing_direction,
            "player_pos": self.player_pos,
            "weapons_remaining": len(self.weapons),
            "enemies_remaining": len(self.enemies),
            "difficulty_level": self.difficulty_level,
            "has_shield": self.has_shield,
            "weapon_type": self.weapon_type,
            "shield_timer": self.shield_timer,
            "weapon_timer": self.weapon_timer,
            "weapon_boxes_remaining": len(self.weapon_boxes)
        }

    def reset_game(self):
        """Reset the game to initial state."""
        self.has_weapon = False
        self.player_facing_direction = "right"
        self.game_over = False
        self.victory = False
        self.score = 0
        self.weapons = []
        self.enemies = []
        self.exit_pos = None
        self.player_pos = (1, 1)
        self.bullets = []
        self.armed_enemies = []
        self.landmarks = []
        self.weapon_boxes = []

        # Reset weapon system
        self.has_shield = False
        self.weapon_type = "none"
        self.shield_timer = 0
        self.weapon_timer = 0
        self.player_bullets = []
        self.last_player_shot = 0

        self._generate_maze()

    def increase_difficulty(self):
        """Increase difficulty level for next maze."""
        self.difficulty_level += 1
        print(f"Difficulty increased to level {self.difficulty_level}")
        self.reset_game()
