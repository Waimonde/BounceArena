# Bounce Arena

Bounce Arena is a local 2-player arcade game built with Python and pygame-ce. The goal is simple: keep the ball inside the arena for as long as possible while your opponent does the same.

## Features
- Two-player local gameplay with separate paddle controls
- Ball trail, glow effects, collision particles, and screen shake
- Bottom platform that keeps the ball alive
- Score tracking and increasing difficulty
- Pause, restart, instructions, and game-over flow
- Optional high-score persistence in JSON

## Run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the game:
   ```bash
   python src/main.py
   ```

## Controls
- Player 1: W / S
- Player 2: Up / Down Arrow
- Pause: ESC
- Restart: R while paused
- Main menu: M from pause/game over/instructions
- Fullscreen: F11
