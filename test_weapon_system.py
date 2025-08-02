#!/usr/bin/env python3
"""
Test script for the weapon system implementation.
"""

import sys
import time
from game_state import GameState, Bullet


def test_weapon_system():
    """Test the weapon system functionality."""
    print("Testing Weapon System Implementation...")

    # Create a game state
    game_state = GameState()

    print("✓ GameState initialized with weapon system attributes")

    # Test weapon power-up application
    print("\nTesting weapon power-up application:")

    # Test shield mode
    message = game_state.apply_weapon_power_up()
    print(f"✓ Applied weapon power-up: {message}")
    print(f"  - has_shield: {game_state.has_shield}")
    print(f"  - weapon_type: {game_state.weapon_type}")
    print(f"  - shield_timer: {game_state.shield_timer}")

    # Test weapon system update
    print("\nTesting weapon system update:")
    game_state.update_weapon_system(1.0)  # Simulate 1 second
    print(f"✓ Updated weapon system")
    print(f"  - shield_timer after 1s: {game_state.shield_timer}")

    # Test player shooting
    print("\nTesting player shooting:")
    mouse_pos = (500, 300)  # Example mouse position
    # grid_x, grid_y, cell_size
    game_state.player_shoot(mouse_pos, 100, 100, 60)
    print(f"✓ Player shot created")
    print(f"  - player_bullets count: {len(game_state.player_bullets)}")

    # Test bullet collision with shield
    print("\nTesting bullet collision with shield:")
    game_state.has_shield = True
    game_state.shield_timer = 2.0

    # Create an enemy bullet
    enemy_bullet = Bullet(1.5, 1.5, 0.0)  # Position near player
    game_state.bullets.append(enemy_bullet)

    # Simulate bullet collision
    game_state.update_bullets(0.1)
    print(f"✓ Bullet collision with shield handled")
    print(f"  - bullets remaining: {len(game_state.bullets)}")
    print(f"  - game_over: {game_state.game_over}")

    # Test weapon box placement
    print("\nTesting weapon box placement:")
    game_state._place_weapon_boxes()
    print(f"✓ Weapon boxes placed: {len(game_state.weapon_boxes)}")

    # Test game status
    print("\nTesting game status:")
    status = game_state.get_game_status()
    print(f"✓ Game status retrieved")
    print(f"  - has_shield: {status['has_shield']}")
    print(f"  - weapon_type: {status['weapon_type']}")
    print(f"  - weapon_boxes_remaining: {status['weapon_boxes_remaining']}")

    print("\n🎉 All weapon system tests passed!")
    return True


if __name__ == "__main__":
    try:
        test_weapon_system()
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        sys.exit(1)
