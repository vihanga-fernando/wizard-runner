# Wizard Runner

A 2D endless runner built with Python and pygame-ce, inspired by Chrome's offline dino game.
You play a wizard sprinting through a dark land, jumping over monsters and using magic to survive.

> ✅ Completed v1.0. Built to practice Python, OOP, game loops, and Git workflows.

## Features

- [x] Wizard character with jump and gravity
- [x] Ground monsters of different sizes
- [x] Flying monsters that appear later in a run
- [x] Speed that increases over time
- [x] Magic energy bar that fills while you survive
- [x] Fireball: destroys monsters it hits
- [x] Shield: protects you with a blink warning before expiring
- [x] Title screen, pause overlay, game over screen, and persistent high score (`highscore.json`)
- [x] Sound effects (`jump.wav`, `shield.wav`, `fireball.wav`, `gameover.wav`)

## How to run

Requires Python 3.12 or newer.

```bash
git clone [https://github.com/vihanga-fernando/wizard-runner.git](https://github.com/vihanga-fernando/wizard-runner.git)
cd wizard-runner
python -m venv .venv
.venv\Scripts\activate
pip install pygame-ce
python main.py
```

## Controls

| Key   | Action              |
|-------|---------------------|
| Space | Jump                |
| X     | Fireball (full bar) |
| C     | Shield (full bar)   |
| P     | Pause               |
| Enter | Start/Restart       |
| Esc   | Exit (Game Over)    |

## Roadmap

- [x] Core movement and obstacles
- [x] Collisions and game over
- [x] Magic abilities
- [x] Menus and HUD
- [x] Final art and polish

## What I'm learning

- Game loops, delta time and frame-independent movement
- Collision detection and hitboxes
- Structuring a project with classes
- Working with Git and GitHub daily

## Tech

- Python 3
- [pygame-ce](https://github.com/pygame-community/pygame-ce)

## Art, audio, and licensing

- **Code:** MIT License (see `LICENSE`).
- **Art:** Most game art was generated with AI (Google Gemini) and is excluded from the MIT License (all rights reserved; do not reuse or redistribute separately).
  - Window icon: [Wizard icons by Magnific on Flaticon](https://www.flaticon.com/free-icons/wizard)
  - Monster icon: [Monster icons by Flat Icons on Flaticon](https://www.flaticon.com/free-icons/monster)
- **Audio:** Sound effects sourced from [Mixkit](https://mixkit.co/) under their respective terms (not covered by the MIT License).
