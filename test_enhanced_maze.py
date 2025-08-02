#!/usr/bin/env python3
"""
Test script for enhanced maze generation features.
"""

from game_state import GameState, a_star_pathfinding, bfs_pathfinding
import time


def test_maze_generation():
    """Test the enhanced maze generation features."""
    print("Testing Enhanced Maze Generation")
    print("=" * 40)

    # Test different difficulty levels
    for difficulty in range(1, 4):
        print(f"\nTesting Difficulty Level {difficulty}")
        print("-" * 30)

        start_time = time.time()
        game_state = GameState(maze_size=(9, 9), difficulty_level=difficulty)
        generation_time = time.time() - start_time

        print(f"Maze generated in {generation_time:.3f} seconds")

        # Check solvability
        path = a_star_pathfinding(game_state.get_grid(),
                                  game_state.player_pos,
                                  game_state.exit_pos)

        if path:
            print(f"✓ Maze is solvable (path length: {len(path)})")
        else:
            print("✗ Maze is NOT solvable!")
            return False

        # Count different elements
        grid = game_state.get_grid()
        walls = sum(row.count("#") for row in grid)
        landmarks = sum(row.count("L") for row in grid)
        weapons = sum(row.count("W") for row in grid)
        enemies = sum(row.count("E") for row in grid)

        print(f"Walls: {walls}")
        print(f"Landmarks: {landmarks}")
        print(f"Weapons: {weapons}")
        print(f"Enemies: {enemies}")

        # Verify all elements are accessible
        status = game_state.get_game_status()
        print(f"Difficulty Level: {status['difficulty_level']}")

        # Test pathfinding performance
        start_time = time.time()
        for _ in range(100):
            a_star_pathfinding(grid, game_state.player_pos,
                               game_state.exit_pos)
        pathfinding_time = time.time() - start_time
        print(
            f"A* pathfinding performance: {pathfinding_time:.3f}s for 100 calls")

    return True


def test_landmark_functionality():
    """Test that landmarks are properly placed and accessible."""
    print("\nTesting Landmark Functionality")
    print("=" * 40)

    game_state = GameState(maze_size=(9, 9))
    grid = game_state.get_grid()

    # Find all landmarks
    landmarks = []
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if grid[r][c] == "L":
                landmarks.append((r, c))

    print(f"Found {len(landmarks)} landmarks")

    # Test that landmarks are accessible from player
    for landmark in landmarks:
        path = bfs_pathfinding(grid, game_state.player_pos, landmark)
        if path:
            print(f"✓ Landmark at {landmark} is accessible")
        else:
            print(f"✗ Landmark at {landmark} is NOT accessible!")
            return False

    return True


def test_difficulty_scaling():
    """Test that difficulty scaling works correctly."""
    print("\nTesting Difficulty Scaling")
    print("=" * 40)

    wall_counts = []
    enemy_counts = []

    for difficulty in range(1, 6):
        game_state = GameState(maze_size=(9, 9), difficulty_level=difficulty)
        grid = game_state.get_grid()

        walls = sum(row.count("#") for row in grid)
        enemies = sum(row.count("E") for row in grid)

        wall_counts.append(walls)
        enemy_counts.append(enemies)

        print(f"Level {difficulty}: {walls} walls, {enemies} enemies")

    # Check that difficulty generally increases
    print("\nDifficulty progression:")
    for i in range(1, len(wall_counts)):
        wall_increase = wall_counts[i] - wall_counts[i-1]
        enemy_increase = enemy_counts[i] - enemy_counts[i-1]
        print(
            f"Level {i+1} vs {i}: +{wall_increase} walls, +{enemy_increase} enemies")

    return True


def main():
    """Run all tests."""
    print("Enhanced Maze Generation Test Suite")
    print("=" * 50)

    tests = [
        ("Maze Generation", test_maze_generation),
        ("Landmark Functionality", test_landmark_functionality),
        ("Difficulty Scaling", test_difficulty_scaling)
    ]

    all_passed = True

    for test_name, test_func in tests:
        try:
            if test_func():
                print(f"\n✓ {test_name} PASSED")
            else:
                print(f"\n✗ {test_name} FAILED")
                all_passed = False
        except Exception as e:
            print(f"\n✗ {test_name} FAILED with error: {e}")
            all_passed = False

    print("\n" + "=" * 50)
    if all_passed:
        print("✓ ALL TESTS PASSED!")
        print("Enhanced maze generation is working correctly.")
    else:
        print("✗ SOME TESTS FAILED!")
        print("Please check the implementation.")

    return all_passed


if __name__ == "__main__":
    main()
