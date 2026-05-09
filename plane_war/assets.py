"""Asset generation — procedurally drawn sprites for planes, bullets, explosions"""

from __future__ import annotations
import math
import random
import pygame


def _blur_surface(surf: pygame.Surface, passes: int = 1) -> pygame.Surface:
    """Simple blur for a softer, more polished look."""
    for _ in range(passes):
        w, h = surf.get_size()
        small = pygame.transform.smoothscale(surf, (w // 2, h // 2))
        surf = pygame.transform.smoothscale(small, (w, h))
    return surf


# ============================================================
#  Player plane — silver-blue sci-fi fighter (pointing up)
# ============================================================
def generate_player_plane() -> pygame.Surface:
    w, h = 64, 72
    surf = pygame.Surface((w, h), pygame.SRCALPHA)

    # --- Fuselage (gradient layers) ---
    fuselage_base_points = [
        (w//2, 2), (w//2+10, h//4+4), (w//2+12, h//2), (w//2+8, h*3//4),
        (w//2-8, h*3//4), (w//2-12, h//2), (w//2-10, h//4+4),
    ]
    inner_offsets = [
        [(0, 4), (-2, 2), (-2, 0), (-2, -4), (2, -4), (2, 0), (2, 2)],
        [(0, 8), (-4, 4), (-5, 2), (-4, -8), (4, -8), (5, 2), (4, 4)],
        [(0, 12), (-6, 8), (-8, 6), (-6, -12), (6, -12), (8, 6), (6, 8)],
    ]
    fuselage_colors = [
        (100, 120, 160), (140, 160, 190), (180, 200, 220), (210, 225, 245),
    ]
    for idx, color in enumerate(fuselage_colors):
        if idx == 0:
            pts = fuselage_base_points
        else:
            off = inner_offsets[idx - 1]
            pts = [(fuselage_base_points[i][0] + off[i][0], fuselage_base_points[i][1] + off[i][1]) for i in range(len(fuselage_base_points))]
        pygame.draw.polygon(surf, color, pts)
    # Outline
    pygame.draw.polygon(surf, (80, 100, 130), fuselage_base_points, width=1)

    # --- Wings (sharper, angular) ---
    left_wing = [(w//2 - 8, h//3 - 2), (w//2 - 32, h//2 + 6), (w//2 - 30, h//2 + 14), (w//2 - 10, h//2)]
    right_wing = [(w//2 + 8, h//3 - 2), (w//2 + 32, h//2 + 6), (w//2 + 30, h//2 + 14), (w//2 + 10, h//2)]
    for wing in (left_wing, right_wing):
        pygame.draw.polygon(surf, (140, 155, 175), wing)
        pygame.draw.polygon(surf, (110, 125, 150), wing, width=2)
        # Panel lines
        for t in (0.35, 0.65):
            mid_x = wing[0][0] + (wing[2][0] - wing[0][0]) * t
            mid_y = wing[0][1] + (wing[2][1] - wing[0][1]) * t
            pygame.draw.line(surf, (100, 115, 140), (wing[0][0], wing[0][1]), (int(mid_x), int(mid_y)), 1)

    # --- Wingtip navigation lights ---
    pygame.draw.circle(surf, (255, 30, 30), (w//2 - 28, h//2 + 10), 3)   # left = red
    pygame.draw.circle(surf, (30, 255, 30), (w//2 + 28, h//2 + 10), 3)  # right = green

    # --- Tail fins (horizontal) ---
    tail_left = [(w//2 - 4, h*3//4 - 4), (w//2 - 18, h - 8), (w//2 - 2, h - 12)]
    tail_right = [(w//2 + 4, h*3//4 - 4), (w//2 + 18, h - 8), (w//2 + 2, h - 12)]
    pygame.draw.polygon(surf, (150, 165, 185), tail_left)
    pygame.draw.polygon(surf, (150, 165, 185), tail_right)
    pygame.draw.polygon(surf, (120, 135, 155), tail_left, width=1)
    pygame.draw.polygon(surf, (120, 135, 155), tail_right, width=1)

    # --- Vertical fin ---
    tail_vert = [(w//2 - 2, h*2//3), (w//2 + 2, h*2//3), (w//2 + 2, h - 10), (w//2 - 2, h - 10)]
    pygame.draw.polygon(surf, (90, 105, 130), tail_vert)
    pygame.draw.polygon(surf, (70, 85, 110), tail_vert, width=1)

    # --- Cockpit (blue with reflection) ---
    cockpit = pygame.Rect(w//2 - 8, h//8, 16, 20)
    pygame.draw.ellipse(surf, (20, 150, 220), cockpit)
    pygame.draw.ellipse(surf, (60, 200, 255), cockpit.inflate(-4, -4))
    # Reflection glint
    glint = pygame.Rect(w//2 - 6, h//8 + 2, 5, 6)
    pygame.draw.ellipse(surf, (180, 230, 255, 160), glint)

    # --- Engine nozzles (4 detail circles) ---
    nozzles = [(w//2 - 11, h*3//4 + 2), (w//2 - 4, h*3//4 + 6), (w//2 + 1, h*3//4 + 6), (w//2 + 7, h*3//4 + 2)]
    for nx, ny in nozzles:
        pygame.draw.ellipse(surf, (60, 60, 60), (nx, ny, 6, 6))
        pygame.draw.ellipse(surf, (40, 40, 40), (nx, ny, 6, 6), width=1)
    # Afterburner glow (static base — dynamic trail done in main.py)
    for nx, ny in [(w//2 - 10, h*3//4 + 6), (w//2 + 4, h*3//4 + 6)]:
        pygame.draw.ellipse(surf, (0, 180, 255, 140), (nx, ny, 5, 12))

    # --- Fuselage stripe ---
    pygame.draw.line(surf, (220, 70, 70), (w//2, h//3 + 4), (w//2, h*2//3 - 4), width=2)

    return _blur_surface(surf)


# ============================================================
#  Enemy plane — dark-red aggressive fighter (pointing down)
# ============================================================
def generate_enemy_plane() -> pygame.Surface:
    w, h = 54, 60
    surf = pygame.Surface((w, h), pygame.SRCALPHA)

    # --- Fuselage (gradient layers, swept-forward look) ---
    enemy_fuse_base = [
        (w//2, h), (w//2+8, h*3//4), (w//2+10, h//2),
        (w//2+6, h//4), (w//2-6, h//4), (w//2-10, h//2), (w//2-8, h*3//4),
    ]
    enemy_fuse_colors = [(90, 15, 15), (130, 30, 30), (170, 50, 50)]
    enemy_fuse_offsets = [
        [(0, -4), (-2, 2), (-2, 0), (-2, 4), (2, 4), (2, 0), (2, 2)],
        [(0, -8), (-4, 4), (-5, 2), (-3, 8), (3, 8), (5, 2), (4, 4)],
    ]
    for idx, color in enumerate(enemy_fuse_colors):
        if idx == 0:
            pts = enemy_fuse_base
        else:
            off = enemy_fuse_offsets[idx - 1]
            pts = [(enemy_fuse_base[i][0] + off[i][0], enemy_fuse_base[i][1] + off[i][1]) for i in range(len(enemy_fuse_base))]
        pygame.draw.polygon(surf, color, pts)
    pygame.draw.polygon(surf, (70, 8, 8), enemy_fuse_base, width=1)

    # --- Wings (swept-forward delta) ---
    left_wing = [(w//2 - 6, h*2//3 - 2), (w//2 - 28, h//2 + 4), (w//2 - 26, h//2 - 4), (w//2 - 7, h//2 - 8)]
    right_wing = [(w//2 + 6, h*2//3 - 2), (w//2 + 28, h//2 + 4), (w//2 + 26, h//2 - 4), (w//2 + 7, h//2 - 8)]
    for wing in (left_wing, right_wing):
        pygame.draw.polygon(surf, (130, 25, 25), wing)
        pygame.draw.polygon(surf, (90, 10, 10), wing, width=2)
        # Wingtip spike
        spike_tip = (wing[1][0], wing[1][1])
        spike_base = (wing[2][0], wing[2][1])
        mid = ((spike_base[0] + spike_tip[0]) // 2, (spike_base[1] + spike_tip[1]) // 2)
        spike_outer = (spike_tip[0] + (2 if spike_tip[0] < w//2 else -2), spike_tip[1] - 3)
        pygame.draw.polygon(surf, (200, 40, 40), [spike_tip, spike_outer, spike_base])

    # --- Tail fins ---
    pygame.draw.polygon(surf, (110, 20, 20), [(w//2 - 3, h//4 + 6), (w//2 - 16, h//8), (w//2, h//8 + 8)])
    pygame.draw.polygon(surf, (110, 20, 20), [(w//2 + 3, h//4 + 6), (w//2 + 16, h//8), (w//2, h//8 + 8)])

    # --- Cockpit (dark yellow) ---
    cockpit = pygame.Rect(w//2 - 5, h*3//4 - 16, 10, 12)
    pygame.draw.ellipse(surf, (160, 120, 15), cockpit)
    pygame.draw.ellipse(surf, (200, 160, 30), cockpit.inflate(-3, -3))
    # Glint
    pygame.draw.ellipse(surf, (230, 200, 60, 100), (w//2 - 2, h*3//4 - 14, 3, 3))

    # --- Panel lines ---
    for y_frac in (0.45, 0.6):
        ly = int(h * y_frac)
        pygame.draw.line(surf, (70, 10, 10), (w//2 - 8, ly), (w//2 + 8, ly), 1)

    # --- Engine exhaust ---
    exhaust = pygame.Rect(w//2 - 5, h//8 - 2, 10, 8)
    pygame.draw.ellipse(surf, (60, 60, 60), exhaust)
    pygame.draw.ellipse(surf, (255, 140, 30, 120), exhaust.inflate(-2, 0))

    # --- Wing markings ---
    pygame.draw.circle(surf, (220, 40, 40), (w//2 - 15, h//2 - 4), 3)
    pygame.draw.circle(surf, (220, 40, 40), (w//2 + 15, h//2 - 4), 3)

    return _blur_surface(surf)


# ============================================================
#  Boss plane — large armored X-wing design (96x108)
# ============================================================
def generate_boss_plane() -> pygame.Surface:
    w, h = 96, 108
    surf = pygame.Surface((w, h), pygame.SRCALPHA)

    # --- Fuselage (slab-sided gradient layers) ---
    boss_fuse_base = [
        (w//2, 4), (w//2+22, h//4+4), (w//2+26, h//2), (w//2+20, h-12),
        (w//2-20, h-12), (w//2-26, h//2), (w//2-22, h//4+4),
    ]
    boss_fuse_colors = [(50, 55, 65), (80, 85, 95), (110, 115, 125)]
    boss_fuse_offsets = [
        [(0, 4), (-4, 2), (-4, 0), (-4, -4), (4, -4), (4, 0), (4, 2)],
        [(0, 8), (-8, 4), (-9, 2), (-8, -8), (8, -8), (9, 2), (8, 4)],
    ]
    for idx, color in enumerate(boss_fuse_colors):
        if idx == 0:
            pts = boss_fuse_base
        else:
            off = boss_fuse_offsets[idx - 1]
            pts = [(boss_fuse_base[i][0] + off[i][0], boss_fuse_base[i][1] + off[i][1]) for i in range(len(boss_fuse_base))]
        pygame.draw.polygon(surf, color, pts)
    # Heavy outline
    pygame.draw.polygon(surf, (30, 35, 45), boss_fuse_base, width=3)

    # --- Upper wings (swept back) ---
    upper_left = [(w//2 - 14, h//3), (w//2 - 46, h//2 + 10), (w//2 - 42, h//2 + 20), (w//2 - 12, h//2)]
    upper_right = [(w//2 + 14, h//3), (w//2 + 46, h//2 + 10), (w//2 + 42, h//2 + 20), (w//2 + 12, h//2)]
    for wing in (upper_left, upper_right):
        pygame.draw.polygon(surf, (80, 25, 25), wing)
        pygame.draw.polygon(surf, (50, 10, 10), wing, width=2)
    # Wing panel lines
    for t in (0.3, 0.6):
        for wing in (upper_left, upper_right):
            px = wing[0][0] + (wing[2][0] - wing[0][0]) * t
            py = wing[0][1] + (wing[2][1] - wing[0][1]) * t
            ox = wing[1][0] + (wing[2][0] - wing[1][0]) * t
            oy = wing[1][1] + (wing[2][1] - wing[1][1]) * t
            pygame.draw.line(surf, (60, 15, 15), (int(px), int(py)), (int(ox), int(oy)), 1)

    # --- Lower wings (forward swept — "X" configuration) ---
    lower_left = [(w//2 - 14, h*2//3), (w//2 - 48, h//2 + 30), (w//2 - 44, h//2 + 18), (w//2 - 12, h//2)]
    lower_right = [(w//2 + 14, h*2//3), (w//2 + 48, h//2 + 30), (w//2 + 44, h//2 + 18), (w//2 + 12, h//2)]
    for wing in (lower_left, lower_right):
        pygame.draw.polygon(surf, (70, 20, 20), wing)
        pygame.draw.polygon(surf, (45, 8, 8), wing, width=2)

    # --- Armored cockpit ---
    cockpit_outer = pygame.Rect(w//2 - 16, h//5 - 2, 32, 26)
    pygame.draw.ellipse(surf, (130, 25, 25), cockpit_outer)
    pygame.draw.ellipse(surf, (60, 10, 10), cockpit_outer, width=2)
    cockpit_inner = pygame.Rect(w//2 - 12, h//5 + 2, 24, 18)
    pygame.draw.ellipse(surf, (200, 70, 30), cockpit_inner)
    # Frame lines
    pygame.draw.line(surf, (50, 50, 50), (w//2, h//5), (w//2, h//5 + 22), 2)
    pygame.draw.line(surf, (50, 50, 50), (w//2 - 10, h//5 + 10), (w//2 + 10, h//5 + 10), 1)
    # Yellow glint
    pygame.draw.ellipse(surf, (240, 200, 40, 120), (w//2 - 4, h//5 + 4, 4, 5))

    # --- "Angry eyes" markings ---
    eye_color = (170, 15, 15)
    left_eye = [(w//2 - 22, h//2 + 8), (w//2 - 38, h//2 + 22), (w//2 - 28, h//2 + 24)]
    right_eye = [(w//2 + 22, h//2 + 8), (w//2 + 38, h//2 + 22), (w//2 + 28, h//2 + 24)]
    pygame.draw.polygon(surf, eye_color, left_eye)
    pygame.draw.polygon(surf, eye_color, right_eye)

    # --- Engine clusters (4 nozzles) ---
    nozzles = [(w//2 - 16, h - 20), (w//2 - 5, h - 18), (w//2 + 3, h - 18), (w//2 + 11, h - 20)]
    for nx, ny in nozzles:
        pygame.draw.ellipse(surf, (50, 50, 50), (nx, ny, 8, 10))
        pygame.draw.ellipse(surf, (30, 30, 30), (nx, ny, 8, 10), width=1)
        pygame.draw.ellipse(surf, (255, 160, 30, 160), (nx + 1, ny + 6, 6, 10))

    # --- Weapon hardpoints ---
    for wx, wy in [(w//2 - 32, h//2 + 14), (w//2 + 27, h//2 + 14), (w//2 - 30, h//2 + 22), (w//2 + 25, h//2 + 22)]:
        pygame.draw.rect(surf, (200, 30, 30), (wx, wy, 5, 5), border_radius=1)

    # --- Red command stripes on upper wings ---
    for wing in (upper_left, upper_right):
        stripe_x = int(wing[1][0] * 0.7 + wing[0][0] * 0.3)
        stripe_y = int(wing[1][1] * 0.7 + wing[0][1] * 0.3)
        stripe_x2 = int(wing[2][0] * 0.7 + wing[3][0] * 0.3)
        stripe_y2 = int(wing[2][1] * 0.7 + wing[3][1] * 0.3)
        dx, dy = stripe_x2 - stripe_x, stripe_y2 - stripe_y
        perp_x, perp_y = -dy * 0.12, dx * 0.12
        pygame.draw.polygon(surf, (220, 40, 40), [
            (stripe_x, stripe_y),
            (stripe_x + perp_x, stripe_y + perp_y),
            (stripe_x2 + perp_x, stripe_y2 + perp_y),
            (stripe_x2, stripe_y2),
        ])

    # --- Ventral fin ---
    vfin = [(w//2 - 2, h//2 + 10), (w//2 + 2, h//2 + 10), (w//2 + 2, h - 14), (w//2 - 2, h - 14)]
    pygame.draw.polygon(surf, (90, 95, 105), vfin)
    pygame.draw.polygon(surf, (60, 65, 75), vfin, width=1)
    pygame.draw.line(surf, (220, 40, 40), (w//2, h//2 + 14), (w//2, h - 16), width=1)

    return _blur_surface(surf, passes=2)


# ============================================================
#  Bullet — energy bolts (player = blue, enemy = red; large for boss)
# ============================================================
def generate_bullet(player: bool = True, large: bool = False) -> pygame.Surface:
    w, h = (10, 28) if large else (6, 20)
    surf = pygame.Surface((w, h), pygame.SRCALPHA)

    if player:
        core = (150, 220, 255)
        edge = (30, 100, 255)
        highlight = (200, 240, 255)
    else:
        core = (255, 100, 50)
        edge = (255, 40, 20)
        highlight = (255, 200, 100)

    # Glow halo
    for i in range(3):
        alpha = 80 - i * 25
        rect = pygame.Rect(i, i, w - i * 2, h - i * 2)
        pygame.draw.ellipse(surf, (*edge, alpha), rect.inflate(4, 4))
    # Main body
    pygame.draw.ellipse(surf, core, pygame.Rect(0, 0, w, h))
    # Bright center top
    pygame.draw.ellipse(surf, highlight, pygame.Rect(1, 0, w - 2, h // 2))

    return surf


# ============================================================
#  Trail particle — afterburner glow
# ============================================================
def generate_trail_particle() -> pygame.Surface:
    size = 12
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.circle(surf, (0, 150, 255, 50), (size // 2, size // 2), 6)
    pygame.draw.circle(surf, (100, 200, 255, 90), (size // 2, size // 2), 3)
    pygame.draw.circle(surf, (200, 240, 255, 140), (size // 2, size // 2), 1)
    return surf


# ============================================================
#  Explosion frames — regular
# ============================================================
def generate_explosion_frames(num_frames: int = 16, num_particles: int = 50) -> list[pygame.Surface]:
    frames = []
    size = 100

    colors = [
        (255, 255, 200),  # white-hot core
        (255, 200, 50),   # bright yellow
        (255, 140, 20),   # orange
        (255, 60, 10),    # red-orange
        (200, 30, 5),     # red
        (140, 20, 5),     # dark red
    ]
    smoke_color = (60, 60, 60)

    particles = []
    for i in range(num_particles):
        angle = random.uniform(0, 2 * math.pi)
        r = random.random()
        if r < 0.6:
            ptype = "core"
            speed = random.uniform(0.8, 3.5)
            psize = random.uniform(2, 6)
            ci = random.randint(0, len(colors) - 1)
        elif r < 0.85:
            ptype = "spark"
            speed = random.uniform(3.0, 6.0)
            psize = random.uniform(1, 3)
            ci = 0
        else:
            ptype = "smoke"
            speed = random.uniform(0.3, 1.0)
            psize = random.uniform(4, 8)
            ci = -1

        vx = math.cos(angle) * speed
        vy = math.sin(angle) * speed
        sx = size // 2 + random.uniform(-8, 8)
        sy = size // 2 + random.uniform(-8, 8)
        particles.append((sx, sy, vx, vy, psize, ci, ptype))

    for frame_i in range(num_frames):
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        progress = frame_i / num_frames

        for px, py, vx, vy, psize, ci, ptype in particles:
            cx = px + vx * progress * 50
            cy = py + vy * progress * 50

            if progress < 0.15:
                scale = progress / 0.15
            else:
                scale = 1.0 - (progress - 0.15) / 0.85
            scale = max(0, scale)

            if ptype == "core":
                alpha = int(255 * (1.0 - progress ** 1.5))
                col = colors[ci]
                draw_size = max(1, int(psize * scale * 1.5))
            elif ptype == "spark":
                alpha = int(200 * (1.0 - progress ** 2.0))
                col = (255, 255, 200)
                draw_size = max(1, int(psize * scale * 2.0))
            else:
                alpha = int(100 * (1.0 - progress) * scale)
                col = smoke_color
                draw_size = max(1, int(psize * scale * 2.5))

            current_alpha = int(alpha * scale)
            if current_alpha > 0:
                pygame.draw.circle(surf, (*col, current_alpha), (int(cx), int(cy)), draw_size)

        # Central flash (first few frames)
        flash_t = progress * 3
        if flash_t < 1.0:
            fa = int(255 * (1.0 - flash_t))
            fr = int(20 * (1.0 - flash_t * 0.5))
            pygame.draw.circle(surf, (255, 255, 255, fa), (size // 2, size // 2), fr)

        frames.append(surf)

    return frames


# ============================================================
#  Explosion frames — boss (bigger, more intense)
# ============================================================
def generate_boss_explosion_frames(num_frames: int = 20, num_particles: int = 80) -> list[pygame.Surface]:
    frames = []
    size = 120

    colors = [
        (255, 255, 220),  # white-hot
        (255, 220, 60),   # bright yellow
        (255, 160, 30),   # vivid orange
        (255, 70, 15),    # bright red-orange
        (220, 35, 8),     # red
        (255, 255, 160),  # extra flash yellow
    ]
    smoke_color = (50, 50, 50)

    particles = []
    for i in range(num_particles):
        angle = random.uniform(0, 2 * math.pi)
        r = random.random()
        if r < 0.55:
            ptype = "core"
            speed = random.uniform(1.0, 4.5)
            psize = random.uniform(2, 7)
            ci = random.randint(0, len(colors) - 1)
        elif r < 0.80:
            ptype = "spark"
            speed = random.uniform(4.0, 8.0)
            psize = random.uniform(1, 3)
            ci = 0
        else:
            ptype = "smoke"
            speed = random.uniform(0.4, 1.3)
            psize = random.uniform(5, 10)
            ci = -1

        vx = math.cos(angle) * speed
        vy = math.sin(angle) * speed
        sx = size // 2 + random.uniform(-10, 10)
        sy = size // 2 + random.uniform(-10, 10)
        particles.append((sx, sy, vx, vy, psize, ci, ptype))

    for frame_i in range(num_frames):
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        progress = frame_i / num_frames

        for px, py, vx, vy, psize, ci, ptype in particles:
            cx = px + vx * progress * 55
            cy = py + vy * progress * 55

            if progress < 0.12:
                scale = progress / 0.12
            else:
                scale = 1.0 - (progress - 0.12) / 0.88
            scale = max(0, scale)

            if ptype == "core":
                alpha = int(255 * (1.0 - progress ** 1.4))
                col = colors[ci]
                draw_size = max(1, int(psize * scale * 1.8))
            elif ptype == "spark":
                alpha = int(220 * (1.0 - progress ** 2.0))
                col = (255, 255, 220)
                draw_size = max(1, int(psize * scale * 2.5))
            else:
                alpha = int(120 * (1.0 - progress) * scale)
                col = smoke_color
                draw_size = max(1, int(psize * scale * 3.0))

            current_alpha = int(alpha * scale)
            if current_alpha > 0:
                pygame.draw.circle(surf, (*col, current_alpha), (int(cx), int(cy)), draw_size)

        # Bigger central flash
        flash_t = progress * 3.5
        if flash_t < 1.0:
            fa = int(255 * (1.0 - flash_t))
            fr = int(30 * (1.0 - flash_t * 0.4))
            pygame.draw.circle(surf, (255, 255, 240, fa), (size // 2, size // 2), fr)
            # Outer shock ring
            shock_r = int(fr * 1.5)
            if shock_r > fr:
                shock_alpha = int(fa * 0.3)
                pygame.draw.circle(surf, (255, 200, 100, shock_alpha), (size // 2, size // 2), shock_r, width=2)

        frames.append(surf)

    return frames
