#!/usr/bin/env python3
"""
Test script for the Maze AI agent.
"""

from maze_ai import MazeAI
from game_state import GameState


def test_ai_agent():
    """Test the AI agent with a simple maze."""
    print("Testing Maze AI Agent...")
    print("=" * 40)

    # Create AI agent
    ai = MazeAI()

    # Test maze (simple example)
    test_maze = [
        ["#", "#", "#", "#", "#", "#"],
        ["#", "P", ".", ".", "W", "#"],
        ["#", ".", "#", ".", ".", "#"],
        ["#", ".", ".", "E", ".", "#"],
        ["#", ".", ".", ".", "X", "#"],
        ["#", "#", "#", "#", "#", "#"]
    ]

    print("Test Maze:")
    for row in test_maze:
        print(" ".join(row))
    print()

    # Test AI decisions
    print("AI Decisions:")
    print("-" * 20)

    # Test without weapon
    print("Without weapon:")
    move = ai.next_move(test_maze, has_weapon=False)
    print(f"Next move: {move}")

    # Test with weapon
    print("With weapon:")
    move = ai.next_move(test_maze, has_weapon=True)
    print(f"Next move: {move}")

    # Test safe moves
    safe_moves = ai.get_safe_moves(test_maze, has_weapon=False)
    print(f"Safe moves (no weapon): {safe_moves}")

    safe_moves = ai.get_safe_moves(test_maze, has_weapon=True)
    print(f"Safe moves (with weapon): {safe_moves}")

    print("\n" + "=" * 40)
    print("AI Agent test completed!")


def test_game_state():
    """Test the game state functionality."""
    print("\nTesting Game State...")
    print("=" * 40)

    # Create game state
    game = GameState((8, 8))

    print("Initial game status:")
    status = game.get_game_status()
    for key, value in status.items():
        print(f"  {key}: {value}")

    print("\nGrid:")
    grid = game.get_grid()
    for row in grid:
        print(" ".join(row))

    print("\nTesting player movement...")

    # Test movement
    moves = ["right", "down", "left", "up"]
    for move in moves:
        success = game.move_player(move)
        print(f"Move {move}: {'Success' if success else 'Failed'}")
        if success:
            print(f"  New position: {game.player_pos}")
            print(f"  Has weapon: {game.has_weapon}")
            print(f"  Score: {game.score}")

    print("\n" + "=" * 40)
    print("Game State test completed!")


if __name__ == "__main__":
    test_ai_agent()
    test_game_state()
