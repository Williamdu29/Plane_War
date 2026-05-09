# Plane War — Arcade Shooter

A classic top-down arcade shooter built with Python and Pygame. All visual assets (planes, bullets, explosions, starfield) are procedurally generated — no external image files needed.

## Features

- **Procedural Starfield** — Multi-layer parallax stars with nebula blobs and twinkling colored giants
- **Enemy Waves** — Regular enemies with wobble movement patterns that increase in spawn rate over time
- **Boss Battles** — Large armored X-wing bosses with dual-shot patterns, HP bars, and dramatic explosions
- **Explosion Effects** — Particle-based explosions with core/spark/smoke layers and central flash
- **Afterburner Trails** — Dynamic fading trail particles behind the player ship
- **Damage System** — HP bar with color-coded gradient (green → yellow → red), invincibility frames, and floating damage numbers
- **Game States** — Title screen, gameplay, pause, and game over with restart

## Project Structure

| File | Purpose |
|---|---|
| `plane_war/main.py` | Game loop, all sprite classes (Player, Enemy, Boss, Bullet, Explosion, TrailParticle, Starfield), collision detection, HUD, and state management |
| `plane_war/assets.py` | Procedural sprite generation — player/enemy/boss planes, bullets, explosion frames, trail particles — all drawn via Pygame primitives |
| `plane_war/settings.py` | All tunable constants — screen dimensions, speeds, HP, spawn intervals, colors |

### Architecture Pipeline

```
settings.py          assets.py
    │                    │
    │  constants         │  generate_player_plane()
    │  screen dims       │  generate_enemy_plane()
    │  speeds/HP         │  generate_boss_plane()
    │  colors            │  generate_bullet()
    │                    │  generate_explosion_frames()
    │                    │  generate_boss_explosion_frames()
    │                    │  generate_trail_particle()
    │                    │
    └────────┬───────────┘
             │
         main.py
             │
    ┌────────┼────────────┐
    │ Game Class          │
    │  ├─ Starfield       │  Background rendering
    │  ├─ Player          │  Input → movement + shooting
    │  ├─ Enemy           │  Spawn loop → wobble AI
    │  ├─ Boss            │  Spawn loop → side-to-side AI + dual shot
    │  ├─ Bullet          │  Projectile (player & enemy)
    │  ├─ Explosion       │  Frame-based animation
    │  ├─ TrailParticle   │  Afterburner fade-out
    │  └─ FloatingText    │  Score/damage popups
    │
    │  Game Loop (60 FPS):
    │    1. Handle events (keyboard, quit)
    │    2. Update starfield
    │    3. Update player (input → move → shoot)
    │    4. Spawn enemies / bosses on timers
    │    5. Update all sprites
    │    6. Collision detection (bullets vs enemies/bosses, enemies vs player)
    │    7. Difficulty scaling (spawn rate increases with score)
    │    8. Draw everything (background → trails → sprites → HUD → overlays)
    └─────────────────────┘
```

## Requirements

- Python 3.8+
- Pygame 2.x

## Installation & Running

```bash
# Clone the repository
git clone https://github.com/Williamdu29/Plane_War.git
cd Plane_War

# Install Pygame
pip install pygame

# Run the game
python plane_war/main.py
```

## Controls

| Key | Action |
|---|---|
| `← ↑ ↓ →` / `W A S D` | Move |
| `Space` | Fire |
| `P` | Pause / Resume |
| `R` | Restart (from game over screen) |
| `Esc` | Quit |

## Game Mechanics

- **Scoring**: +10 per enemy kill, +100 per boss kill
- **HP System**: Player starts with 100 HP. Enemies deal 20 damage on contact; boss bullets deal 15 damage. Invincibility frames (1.5s) after each hit
- **Difficulty Scaling**: Enemy spawn interval decreases by 50ms per 100 points scored, down to a minimum of 400ms
- **Bosses**: Spawn every 15–25 seconds, up to 2 simultaneous bosses. Each boss has 50 HP and fires dual shots every 800ms

---

Developed by William Du
