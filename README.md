# 2D Maze Game with AI Agent

A Python-based 2D maze game featuring an intelligent AI agent that can navigate through mazes, collect weapons, defeat enemies, and reach the exit.

## 🎮 Game Features

- **2D Grid-based Maze**: Randomly generated mazes with walls, enemies, weapons, and exits
- **AI Agent**: Intelligent pathfinding using BFS algorithm
- **Weapon System**: Collect weapons to defeat enemies
- **Score System**: Earn points for collecting weapons and defeating enemies
- **Dual Mode**: Play manually or watch the AI play automatically
- **Real-time Visualization**: Beautiful Pygame-based graphics

## 🧠 AI Agent Capabilities

The AI agent uses Breadth-First Search (BFS) pathfinding to:
- Find the shortest path to the exit
- Collect weapons when unarmed
- Avoid enemies when weaponless
- Defeat enemies when armed
- Navigate around walls and obstacles

## 🎯 Game Elements

- **P** - Player (Green)
- **E** - Enemy (Red) 
- **W** - Weapon (Yellow) - Uses Ulweapon.png
- **X** - Exit (Cyan)
- **#** - Wall (Gray)
- **.** - Empty space (Dark gray)

## 🚀 Installation & Setup

1. **Activate the conda environment**:
   ```bash
   conda activate 2Dgame
   ```

2. **Install dependencies** (if not already installed):
   ```bash
   pip install pygame
   ```

## 🎮 How to Play

### Running the Game
```bash
python maze_game.py
```

### Controls
- **Arrow Keys**: Move player (manual mode)
- **A** or **Space**: Toggle AI mode on/off
- **R**: Reset game with new maze
- **P**: Toggle path display (future feature)
- **ESC**: Quit game

### Game Modes
1. **AI Mode (Default)**: Watch the AI agent play automatically
2. **Manual Mode**: Control the player yourself using arrow keys

## 🧪 Testing

Run the test script to verify AI agent functionality:
```bash
python test_ai.py
```

## 📁 Project Structure

```
2D-Maze-/
├── maze_game.py      # Main game file with Pygame integration
├── maze_ai.py        # AI agent with pathfinding logic
├── game_state.py     # Game state management and maze generation
├── test_ai.py        # Test script for AI functionality
├── README.md         # This file
└── apple.py          # (Empty file)
```

## 🧩 Technical Details

### AI Algorithm
- **Pathfinding**: BFS (Breadth-First Search)
- **Priority System**: Exit > Weapon (if unarmed) > Safe path
- **Enemy Avoidance**: Intelligent routing around enemies when unarmed
- **Weapon Collection**: Prioritizes weapon pickup when vulnerable

### Game State Management
- **Random Maze Generation**: Procedurally generated mazes
- **Dynamic Scoring**: Points for weapons (+5) and enemies (+10)
- **State Tracking**: Player position, weapon status, game status
- **Collision Detection**: Wall, enemy, weapon, and exit interactions

### Rendering System
- **Pygame Graphics**: Smooth 60 FPS rendering
- **Color-coded Elements**: Easy visual identification
- **Real-time UI**: Score, status, and controls display
- **Responsive Design**: Centered grid with UI overlay

## 🎯 Game Objectives

1. **Primary Goal**: Reach the exit (X) to win
2. **Secondary Goals**: 
   - Collect weapons (W) to become armed
   - Defeat enemies (E) for points
   - Achieve high scores

## 🔧 Customization

### Modifying AI Behavior
Edit `maze_ai.py` to change:
- Pathfinding algorithm (BFS → A*, Dijkstra, etc.)
- Priority weights for different targets
- Enemy avoidance strategies

### Adjusting Game Parameters
Edit `game_state.py` to modify:
- Maze size and complexity
- Number of weapons and enemies
- Scoring system
- Game mechanics

### Visual Customization
Edit `maze_game.py` to change:
- Colors and visual themes
- UI layout and information display
- Animation and effects

## 🚀 Future Enhancements

- [ ] A* pathfinding for more efficient AI
- [ ] Multiple difficulty levels
- [ ] Enemy AI movement
- [ ] Power-ups and special abilities
- [ ] Level progression system
- [ ] Sound effects and music
- [ ] Save/load game states
- [ ] Multiplayer support

## 📊 Performance

- **Frame Rate**: 60 FPS
- **AI Response Time**: 0.5 seconds between moves
- **Memory Usage**: Minimal (< 50MB)
- **Compatibility**: Python 3.9+, Pygame 2.6+

## 🤝 Contributing

Feel free to enhance the game by:
1. Improving the AI algorithms
2. Adding new game features
3. Optimizing performance
4. Enhancing the visual design

## 📝 License

This project is open source and available under the MIT License.

---

**Enjoy playing the 2D Maze Game with AI Agent!** 🎮✨ 