#!/usr/bin/env python3
"""
Script to create placeholder images for the maze game.
This creates simple colored squares as placeholders for your custom images.
"""

import pygame
import os


def create_placeholder_image(filename: str, color: tuple, size: int = 64):
    """Create a simple placeholder image."""
    # Initialize pygame for image creation
    pygame.init()

    # Create surface
    surface = pygame.Surface((size, size))
    surface.fill(color)

    # Add a border
    pygame.draw.rect(surface, (255, 255, 255), (0, 0, size, size), 2)

    # Save image
    pygame.image.save(surface, filename)
    print(f"Created {filename}")


def main():
    """Create all placeholder images."""
    # Create assets directory
    assets_dir = "assets"
    if not os.path.exists(assets_dir):
        os.makedirs(assets_dir)
        print(f"Created {assets_dir} directory")

    # Define placeholder images
    placeholders = {
        "player.png": (0, 255, 0),      # Green
        "enemy.png": (255, 0, 0),       # Red
        "Ulweapon.png": (255, 255, 0),    # Yellow
        "exit.png": (0, 255, 255),      # Cyan
        "wall.png": (100, 100, 100),    # Gray
        "bullet.png": (255, 100, 0),    # Orange-red
        "Ulplayer.png": (0, 200, 255),  # Light blue for new player sprite
    }

    # Create placeholder images
    for filename, color in placeholders.items():
        filepath = os.path.join(assets_dir, filename)
        create_placeholder_image(filepath, color)

    # Create a simple background
    pygame.init()
    bg_surface = pygame.Surface((800, 600))
    bg_surface.fill((20, 20, 50))  # Dark blue

    # Add some pattern
    for i in range(0, 800, 50):
        for j in range(0, 600, 50):
            pygame.draw.rect(bg_surface, (30, 30, 70), (i, j, 25, 25))

    pygame.image.save(bg_surface, os.path.join(assets_dir, "background.png"))
    print("Created background.png")

    print("\nPlaceholder images created!")
    print("Replace these with your custom images:")
    print("- player.png: Your character sprite")
    print("- enemy.png: Enemy sprite")
    print("- Ulweapon.png: Weapon sprite")
    print("- exit.png: Exit/door sprite")
    print("- wall.png: Wall texture")
    print("- background.png: Background image")
    print("\nImage specifications:")
    print("- Recommended size: 64x64 pixels for sprites")
    print("- Format: PNG (transparent background supported)")
    print("- Background: 800x600 pixels")


if __name__ == "__main__":
    main()
