"""
How to play the 2D Maze Game with AI Agent:

## 🚀 Quick Start

1. **Activate the conda environment:**
   ```bash
   conda activate 2Dgame
   ```

2. **Run the basic game:**
   ```bash
   python maze_game.py
   ```

3. **Run the enhanced game with image support:**
   ```bash
   python maze_game_enhanced.py
   ```

## 🖼️ Adding Custom Images

### **Required Images (5 total):**
1. **player.png** - Your character sprite (64x64px recommended)
2. **enemy.png** - Enemy sprite (64x64px recommended)
3. **Ulweapon.png** - Weapon sprite (64x64px recommended)
4. **exit.png** - Exit/door sprite (64x64px recommended)
5. **wall.png** - Wall texture (64x64px recommended)

### **Optional Images:**
6. **background.png** - Background image (800x600px)

### **How to Add Images:**

1. **Create placeholder images for testing:**
   ```bash
   python create_placeholder_images.py
   ```

2. **Replace placeholders with your custom images:**
   - Place your images in the `assets/` folder
   - Use PNG format for transparency support
   - Recommended size: 64x64 pixels for sprites
   - Background: 800x600 pixels

3. **Image specifications:**
   - Format: PNG (supports transparency)
   - Sprite size: 64x64 pixels (will be scaled automatically)
   - Background size: 800x600 pixels
   - Color depth: 24-bit RGB

## 🎮 Game Controls

- **Arrow Keys**: Move player (manual mode)
- **A** or **Space**: Toggle AI mode on/off
- **I**: Toggle between images and colors (enhanced version)
- **R**: Reset game with new maze
- **P**: Toggle path display
- **ESC**: Quit game

## 🧪 Testing

Run the test script to verify everything works:
```bash
python test_ai.py
```

## 📁 Project Structure

```
2D-Maze-/
├── maze_game.py              # Basic game (colors only)
├── maze_game_enhanced.py     # Enhanced game (with images)
├── maze_ai.py               # AI agent logic
├── game_state.py            # Game state management
├── test_ai.py              # Test script
├── create_placeholder_images.py  # Create placeholder images
├── assets/                  # Your images go here
│   ├── player.png
│   ├── enemy.png
│   ├── Ulweapon.png
│   ├── exit.png
│   ├── wall.png
│   └── background.png
└── README.md               # Detailed documentation
```

## 🎯 Game Objectives

1. **Primary Goal**: Reach the exit (X) to win
2. **Secondary Goals**: 
   - Collect weapons (W) to become armed
   - Defeat enemies (E) for points
   - Achieve high scores

## 🧠 AI Agent Features

- **Intelligent Pathfinding**: Uses BFS algorithm
- **Weapon Priority**: Collects weapons when unarmed
- **Enemy Avoidance**: Routes around enemies when vulnerable
- **Exit Focus**: Always prioritizes reaching the exit
- **Adaptive Behavior**: Changes strategy based on weapon status

## 🔧 Troubleshooting

**If images don't load:**
- Check that images are in the `assets/` folder
- Verify image filenames match exactly (case-sensitive)
- Use PNG format for best compatibility
- Press 'I' to toggle between images and colors

**If game doesn't start:**
- Make sure you're in the correct conda environment
- Verify pygame is installed: `pip install pygame`
- Check Python version: `python --version`

## 🚀 Advanced Features

- **Dual Mode**: Watch AI play or control manually
- **Real-time UI**: Score, status, and controls display
- **Dynamic Scoring**: Points for weapons (+5) and enemies (+10)
- **Random Mazes**: Each game is different
- **Smooth Graphics**: 60 FPS rendering

Enjoy playing the 2D Maze Game with AI Agent! 🎮✨
"""
