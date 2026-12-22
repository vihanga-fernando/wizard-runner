# Wizard Runner

A 2D endless runner built with Python and pygame-ce, inspired by Chrome's offline dino game.
You play a wizard sprinting through a dark land, jumping over monsters and using magic to survive.

> 🚧 Work in progress. I'm building this to learn game development, and I commit progress regularly.

## Features

- [x] Wizard character with jump and gravity
- [x] Ground monsters of different sizes
- [ ] Flying monsters that appear later in a run
- [ ] Speed that increases over time
- [x] Magic energy bar that fills while you survive
- [x] Fireball: destroys monsters it hits
- [ ] Shield: protects you for 5 seconds
- [ ] Menu, game over screen and session high score

## How to run

Requires Python 3.12 or newer.

```bash
git clone [https://github.com/vihanga-fernando/wizard-runner.git](https://github.com/vihanga-fernando/wizard-runner.git)
cd wizard-runner
python -m venv .venv
.venv\Scripts\activate
pip install pygame-ce
python main.py

## Controls

| Key   | Action              |
|-------|---------------------|
| Space | Jump                |
| X     | Fireball (full bar) |
| C     | Shield (full bar)   |
| P     | Pause               |

## Roadmap

- [x] Core movement and obstacles
- [ ] Collisions and game over
- [x] Magic abilities
- [ ] Menus and HUD
- [ ] Final art and polish

## What I'm learning

- Game loops, delta time and frame-independent movement
- Collision detection and hitboxes
- Structuring a project with classes
- Working with Git and GitHub daily

## Tech

- Python 3
- [pygame-ce](https://github.com/pygame-community/pygame-ce)

## Art and licensing

- **Code:** MIT License (see `LICENSE`).
- **Art:** The game art was generated with AI (Google Gemini). It is **not** covered by the MIT license, and I do not grant permission to reuse it.
