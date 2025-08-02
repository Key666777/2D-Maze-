#!/bin/bash

echo "Installing 2D Maze Game dependencies..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check Python version
python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "Error: Python $python_version is installed, but Python $required_version or higher is required."
    exit 1
fi

echo "Python version: $python_version"

# Install dependencies
echo "Installing pygame..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "Installation completed successfully!"
    echo ""
    echo "To run the game, use:"
    echo "  python3 maze_game_large.py"
    echo ""
    echo "Or install the game globally:"
    echo "  pip3 install -e ."
    echo "  maze-game"
else
    echo "Installation failed. Please check the error messages above."
    exit 1
fi 