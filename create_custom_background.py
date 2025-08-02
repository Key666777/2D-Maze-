#!/usr/bin/env python3
"""
Script to create a beautiful custom background for the maze game.
"""

import pygame
import os
import random


def create_space_background():
    """Create a beautiful space-themed background."""
    pygame.init()

    # Create surface
    surface = pygame.Surface((800, 600))

    # Create gradient background (dark blue to black)
    for y in range(600):
        # Gradient from dark blue to black
        blue = max(10, 50 - (y * 0.07))
        green = max(5, 20 - (y * 0.03))
        red = max(5, 15 - (y * 0.02))
        color = (red, green, blue)
        pygame.draw.line(surface, color, (0, y), (800, y))

    # Add stars
    for _ in range(200):
        x = random.randint(0, 800)
        y = random.randint(0, 600)
        brightness = random.randint(100, 255)
        star_color = (brightness, brightness, brightness)
        pygame.draw.circle(surface, star_color, (x, y), 1)

    # Add some brighter stars
    for _ in range(20):
        x = random.randint(0, 800)
        y = random.randint(0, 600)
        pygame.draw.circle(surface, (255, 255, 255), (x, y), 2)

    # Add nebula effect (subtle colored clouds)
    for _ in range(5):
        center_x = random.randint(100, 700)
        center_y = random.randint(100, 500)
        radius = random.randint(50, 150)

        # Choose nebula color
        colors = [(100, 50, 150), (150, 50, 100), (50, 100, 150)]
        nebula_color = random.choice(colors)

        for i in range(radius):
            alpha = max(0, 50 - (i * 0.5))
            color = (nebula_color[0]//3, nebula_color[1] //
                     3, nebula_color[2]//3)
            pygame.draw.circle(surface, color, (center_x, center_y), i, 1)

    return surface


def create_fantasy_background():
    """Create a fantasy-themed background."""
    pygame.init()

    # Create surface
    surface = pygame.Surface((800, 600))

    # Create gradient background (dark brown to black)
    for y in range(600):
        # Gradient from dark brown to black
        red = max(20, 60 - (y * 0.07))
        green = max(10, 30 - (y * 0.04))
        blue = max(5, 15 - (y * 0.02))
        color = (red, green, blue)
        pygame.draw.line(surface, color, (0, y), (800, y))

    # Add stone texture pattern
    for x in range(0, 800, 40):
        for y in range(0, 600, 40):
            # Stone blocks
            stone_color = (40, 40, 45)
            pygame.draw.rect(surface, stone_color, (x, y, 35, 35))

            # Stone highlights
            highlight_color = (60, 60, 65)
            pygame.draw.line(surface, highlight_color, (x, y), (x + 35, y), 2)
            pygame.draw.line(surface, highlight_color, (x, y), (x, y + 35), 2)

    # Add torch lighting effect
    torch_positions = [(200, 150), (600, 150), (400, 450)]
    for torch_x, torch_y in torch_positions:
        for radius in range(100, 0, -5):
            alpha = max(0, 30 - (radius * 0.3))
            color = (alpha + 20, alpha + 10, 0)
            pygame.draw.circle(surface, color, (torch_x, torch_y), radius, 1)

    return surface


def create_tech_background():
    """Create a tech-themed background."""
    pygame.init()

    # Create surface
    surface = pygame.Surface((800, 600))

    # Create gradient background (dark green to black)
    for y in range(600):
        # Gradient from dark green to black
        green = max(10, 40 - (y * 0.05))
        blue = max(5, 20 - (y * 0.03))
        red = max(5, 15 - (y * 0.02))
        color = (red, green, blue)
        pygame.draw.line(surface, color, (0, y), (800, y))

    # Add circuit board pattern
    for x in range(0, 800, 60):
        for y in range(0, 600, 60):
            # Circuit lines
            line_color = (20, 60, 20)
            pygame.draw.line(surface, line_color, (x, y), (x + 60, y), 1)
            pygame.draw.line(surface, line_color, (x, y), (x, y + 60), 1)

    # Add connection points
    for x in range(30, 800, 60):
        for y in range(30, 600, 60):
            if random.random() < 0.3:  # 30% chance
                pygame.draw.circle(surface, (0, 100, 0), (x, y), 3)

    # Add glowing elements
    for _ in range(15):
        x = random.randint(50, 750)
        y = random.randint(50, 550)
        pygame.draw.circle(surface, (0, 150, 0), (x, y), 2)

    return surface


def create_nature_background():
    """Create a nature-themed background."""
    pygame.init()

    # Create surface
    surface = pygame.Surface((800, 600))

    # Create gradient background (dark green to black)
    for y in range(600):
        # Gradient from dark green to black
        green = max(15, 50 - (y * 0.06))
        blue = max(10, 30 - (y * 0.04))
        red = max(5, 20 - (y * 0.03))
        color = (red, green, blue)
        pygame.draw.line(surface, color, (0, y), (800, y))

    # Add tree/plant silhouettes
    for x in range(0, 800, 100):
        # Tree trunk
        trunk_color = (30, 20, 10)
        pygame.draw.rect(surface, trunk_color, (x + 40, 400, 20, 200))

        # Tree foliage
        foliage_color = (20, 40, 20)
        for i in range(3):
            center_x = x + 50 + random.randint(-10, 10)
            center_y = 350 - (i * 30)
            radius = 40 - (i * 10)
            pygame.draw.circle(surface, foliage_color,
                               (center_x, center_y), radius)

    # Add ground texture
    for x in range(0, 800, 20):
        for y in range(500, 600, 20):
            ground_color = (25, 35, 25)
            pygame.draw.rect(surface, ground_color, (x, y, 15, 15))

    return surface


def main():
    """Create different background options."""
    # Create assets directory
    assets_dir = "assets"
    if not os.path.exists(assets_dir):
        os.makedirs(assets_dir)
        print(f"Created {assets_dir} directory")

    print("Creating custom backgrounds...")

    # Create different background options
    backgrounds = {
        "space": create_space_background(),
        "fantasy": create_fantasy_background(),
        "tech": create_tech_background(),
        "nature": create_nature_background()
    }

    # Save backgrounds
    for name, surface in backgrounds.items():
        filename = f"background_{name}.png"
        filepath = os.path.join(assets_dir, filename)
        pygame.image.save(surface, filepath)
        print(f"Created {filename}")

    # Create default background (space theme)
    default_background = create_space_background()
    default_filepath = os.path.join(assets_dir, "background.png")
    pygame.image.save(default_background, default_filepath)
    print(f"Created background.png (default)")

    print("\nBackground options created:")
    print("- background.png (default space theme)")
    print("- background_space.png")
    print("- background_fantasy.png")
    print("- background_tech.png")
    print("- background_nature.png")
    print("\nTo use a different background:")
    print("1. Rename your preferred background to 'background.png'")
    print("2. Or modify the game code to load a specific background")
    print("\nRun the game to see your custom background!")

    pygame.quit()


if __name__ == "__main__":
    main()
