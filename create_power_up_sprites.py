import pygame
import os


def create_power_up_sprites():
    """Create power-up sprite images for the enhanced maze game."""
    pygame.init()

    # Create assets directory if it doesn't exist
    assets_dir = "assets"
    if not os.path.exists(assets_dir):
        os.makedirs(assets_dir)

    # Power-up configurations
    power_ups = {
        "shield.png": {
            "color": (0, 255, 255),  # Cyan
            "symbol": "S",
            "description": "Shield - protects from one bullet"
        },
        "teleport.png": {
            "color": (255, 0, 255),  # Magenta
            "symbol": "T",
            "description": "Teleport - moves to random location"
        },
        "slowmo.png": {
            "color": (255, 255, 0),  # Yellow
            "symbol": "S",
            "description": "Slow Motion - slows enemies and bullets"
        },
        "magnet.png": {
            "color": (255, 165, 0),  # Orange
            "symbol": "M",
            "description": "Magnet - collects nearby score tiles"
        }
    }

    # Create each power-up sprite
    for filename, config in power_ups.items():
        # Create 32x32 surface
        surface = pygame.Surface((32, 32))
        surface.fill(config["color"])

        # Add border
        pygame.draw.rect(surface, (255, 255, 255), (0, 0, 32, 32), 2)

        # Add symbol
        font = pygame.font.Font(None, 24)
        text = font.render(config["symbol"], True, (0, 0, 0))
        text_rect = text.get_rect(center=(16, 16))
        surface.blit(text, text_rect)

        # Save to assets directory
        filepath = os.path.join(assets_dir, filename)
        pygame.image.save(surface, filepath)
        print(f"Created {filename}: {config['description']}")

    pygame.quit()
    print("\nPower-up sprites created successfully!")


if __name__ == "__main__":
    create_power_up_sprites()
