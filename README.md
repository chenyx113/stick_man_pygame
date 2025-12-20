# Stickman Pygame

An interactive stickman game built with Pygame. Collect stars to increase score, shoot bullets to destroy triangle obstacles, use explosions for area clearance and shields, level up to grow stronger, and survive as long as possible with a health system.

## Features

- Control modes: Choose between keyboard (arrow keys) or mouse-follow at game start, switch anytime with Ctrl+M/K.
- Collectible stars: Moving stars that increase score on collection.
- Triangle obstacles: Moving enemies that damage the stickman on collision (reduce health by 1).
- Shooting system: Hold `A` to shoot bullets; bullet count increases with level (starts at 1, up to 4).
- Explosion ability: Press `Space` to trigger an explosion (costs 1 score), clears nearby stars/triangles, and grants a 3-second shield.
- Health system: Stickman starts with 5 health; game over when health reaches 0.
- Shield: Temporary invincibility after explosion, with visual halo effect.
- Level-up system: Level up at scores 20, 40, 60; increases stickman size, speed, and game difficulty (faster/more obstacles). Celebrated with fireworks and pop-up messages.
- Visual effects: Pop-up texts, fireworks, explosion particles, and shield halo.
- Game over screen: Option to restart or exit when health depletes.

## Controls

- Arrow keys: Move the stickman in keyboard mode.
- Mouse: Move toward cursor in mouse mode.
- Ctrl+M: Switch to mouse-follow mode.
- Ctrl+K: Switch to keyboard mode.
- A: Hold to shoot bullets (continuous shooting with cooldown).
- Space: Trigger explosion (costs 1 score, clears area, activates shield).
- Esc: Quit the game.
- Game over screen: Up/Down arrows to select Restart/Exit, Enter/Space to confirm.

## Project Structure

```
stickman-pygame/
├── main.py                 # Game entry point, main loop, and event handling
├── src/
│   ├── stickman.py         # Stickman class: rendering, animation, health, shield, level-up
│   ├── controls.py         # Movement handling: keyboard and mouse modes
│   ├── config.py           # Game configuration: dimensions, colors, intervals, thresholds
│   ├── entity_manager.py   # Manages entities: stars, triangles, bullets, fireworks, pop texts
│   ├── collision_manager.py # Handles collisions: scoring, damage, explosions
│   ├── game_logic.py       # Game state: levels, difficulty, spawning, game over
│   └── ui_manager.py       # UI rendering: entities, HUD, game over screen
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

## Requirements

- Python 3.8+
- Pygame

Install dependencies and run:

```bash
pip install -r requirements.txt
python main.py
```

## Notes

This README reflects the current code: health system, shooting mechanics, updated controls (A for shooting, Space for explosion), modular architecture with managers, and level progression. Tweak settings in `src/config.py`, mechanics in respective modules.