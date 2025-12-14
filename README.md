# Stickman Pygame

An interactive stickman game built with Pygame. Collect stars, avoid triangle obstacles, use explosions, gain shields, and level up — with colorful visual effects.
<img width="801" height="638" alt="截图 2025-12-14 13-16-16" src="https://github.com/user-attachments/assets/83221757-5d0b-41fe-a484-cce59cf8dde9" />


## Features

- Keyboard and mouse control modes.
- Collectible moving stars that increase score.
- Moving triangle obstacles that deduct score on collision.
- Explosion ability (press `A`) that clears nearby objects and grants a temporary shield (costs 1 score).
- Shield visual and timer (3 seconds after explosion).
- Level-up system: at certain score thresholds the stickman grows, gains speed, and difficulty increases. Fireworks and pop-up messages celebrate level-ups.
- Visual effects: pop-up texts, fireworks, and colorful explosion particles.

## Controls

- Arrow keys: move the stickman in keyboard mode.
- Ctrl+M: enable mouse-follow mode (stickman moves toward the mouse).
- Ctrl+K: switch back to keyboard mode.
- A: trigger an explosion (costs 1 score). Explosion clears nearby stars/triangles and gives a 3s shield.
- Esc: quit the game.

## Project Structure

```
stickman-pygame
├── main.py          # Game entry point and main loop
├── src
│   ├── stickman.py  # Stickman class, rendering and animation
│   └── controls.py  # Movement handling (keyboard / mouse)
├── requirements.txt # Python dependencies (pygame)
└── README.md        # This file
```

## Requirements

- Python 3.8+ (the project used Python 3.8 in development)
- Pygame

Install dependencies and run:

```bash
pip install -r requirements.txt
python main.py
```

## Notes

This README was updated to reflect the current code: explosion, shield, mouse mode, triangle obstacles, pop-up texts, fireworks, and level-up logic. Feel free to tweak thresholds, speeds, colors and timings in `main.py` and `src/stickman.py`.
