"""Plane War — Arcade Shooter"""

from __future__ import annotations
import random
import math
import sys
import pygame

from settings import *
from assets import (
    generate_player_plane,
    generate_enemy_plane,
    generate_boss_plane,
    generate_bullet,
    generate_explosion_frames,
    generate_boss_explosion_frames,
    generate_trail_particle,
)


# ============================================================
#  Starfield background
# ============================================================
class Starfield:
    def __init__(self):
        # Classic star layers
        self.layers = []
        for layer in range(STAR_LAYERS):
            stars = []
            speed = 0.5 + layer * 0.8
            for _ in range(STARS_PER_LAYER):
                x = random.randint(0, SCREEN_WIDTH)
                y = random.randint(0, SCREEN_HEIGHT)
                size = random.uniform(0.5, 2.0 - layer * 0.3)
                brightness = random.randint(80, 255)
                stars.append([x, y, size, brightness])
            self.layers.append({"stars": stars, "speed": speed})

        # Nebula blobs
        self.nebula_blobs = []
        for _ in range(NEBULA_BLOBS):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            radius = random.randint(50, 140)
            color = random.choice([
                (60, 20, 80),    # purple
                (15, 30, 80),    # blue
                (80, 20, 20),    # red
                (20, 50, 20),    # green
                (60, 30, 15),    # orange
            ])
            alpha = random.randint(6, 14)
            speed = random.uniform(NEBULA_SPEED_MIN, NEBULA_SPEED_MAX)
            pulse_speed = random.uniform(0.005, 0.015)
            pulse_phase = random.uniform(0, 2 * math.pi)
            self.nebula_blobs.append({
                "x": x, "y": y, "radius": radius, "color": color,
                "alpha": alpha, "speed": speed,
                "pulse_speed": pulse_speed, "pulse_phase": pulse_phase,
            })

        # Colored giant stars
        self.colored_stars = []
        for _ in range(COLORED_STARS_COUNT):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            color = random.choice([
                (200, 100, 80),    # red giant
                (100, 160, 255),   # blue giant
                (255, 200, 100),   # orange giant
                (200, 200, 255),   # white-blue
            ])
            size = random.uniform(1.5, 3.0)
            speed = random.uniform(0.2, 0.5)
            phase = random.uniform(0, 2 * math.pi)
            self.colored_stars.append([x, y, size, color, speed, phase])

    def update(self):
        # Classic stars
        for layer in self.layers:
            for star in layer["stars"]:
                star[1] += layer["speed"]
                if star[1] > SCREEN_HEIGHT:
                    star[1] = 0
                    star[0] = random.randint(0, SCREEN_WIDTH)
                star[3] = max(60, min(255, star[3] + random.randint(-12, 12)))

        # Nebula
        for blob in self.nebula_blobs:
            blob["y"] += blob["speed"]
            if blob["y"] > SCREEN_HEIGHT + blob["radius"]:
                blob["y"] = -blob["radius"]
                blob["x"] = random.randint(0, SCREEN_WIDTH)
            blob["pulse_phase"] += blob["pulse_speed"]

        # Colored stars
        for star in self.colored_stars:
            star[1] += star[4]
            if star[1] > SCREEN_HEIGHT:
                star[1] = 0
                star[0] = random.randint(0, SCREEN_WIDTH)
            star[5] += 0.05

    def draw(self, screen: pygame.Surface):
        # Nebula (behind everything)
        for blob in self.nebula_blobs:
            pulse = 0.7 + 0.3 * math.sin(blob["pulse_phase"])
            r, g, b = blob["color"]
            alpha = max(0, min(255, int(blob["alpha"] * pulse)))
            if alpha > 0:
                rad = int(blob["radius"])
                nebula_surf = pygame.Surface((rad * 2, rad * 2))
                nebula_surf.set_colorkey((0, 0, 0))
                for i in range(3):
                    ri = int(rad * (1.0 - i * 0.25))
                    ai = int(alpha * (1.0 - i * 0.3))
                    pygame.draw.circle(nebula_surf, (r, g, b), (rad, rad), ri)
                nebula_surf.set_alpha(alpha)
                screen.blit(nebula_surf, (int(blob["x"] - rad), int(blob["y"] - rad)))

        # Classic stars
        for layer in self.layers:
            for star in layer["stars"]:
                x, y, size, brightness = star
                c = brightness
                pygame.draw.circle(screen, (c, c, int(c * 0.9)),
                                   (int(x), int(y)), max(0.5, size))

        # Colored giants
        for star in self.colored_stars:
            x, y, size, color, _, phase = star
            twinkle = 0.7 + 0.3 * math.sin(phase)
            cr = int(color[0] * twinkle)
            cg = int(color[1] * twinkle)
            cb = int(color[2] * twinkle)
            pygame.draw.circle(screen, (cr, cg, cb),
                               (int(x), int(y)), max(0.5, size * twinkle))


# ============================================================
#  Player
# ============================================================
class Player(pygame.sprite.Sprite):
    def __init__(self, sprite_sheet: pygame.Surface):
        super().__init__()
        self.image = sprite_sheet
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 40
        self.speed = PLAYER_SPEED
        self.hp = PLAYER_MAX_HP
        self.last_shot = 0
        self.invincible_until = 0
        self.alive = True

    def update(self, keys, current_time, bullets_group, bullet_img):
        if not self.alive:
            return

        dx = 0
        dy = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = self.speed

        self.rect.x += dx
        self.rect.y += dy
        self.rect.clamp_ip(pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))

        if keys[pygame.K_SPACE]:
            self.shoot(current_time, bullets_group, bullet_img)

    def shoot(self, current_time, bullets_group, bullet_img):
        if current_time - self.last_shot < PLAYER_SHOOT_COOLDOWN:
            return
        self.last_shot = current_time
        bullet = Bullet(bullet_img, self.rect.centerx, self.rect.top,
                        -BULLET_SPEED, friendly=True)
        bullets_group.add(bullet)

    def hit(self, current_time):
        if current_time < self.invincible_until:
            return False
        self.hp -= PLAYER_DAMAGE
        self.invincible_until = current_time + PLAYER_INVINCIBLE_TIME
        if self.hp <= 0:
            self.hp = 0
            self.alive = False
        return True

    def hit_from_bullet(self, current_time, damage):
        if current_time < self.invincible_until:
            return False
        self.hp -= damage
        self.invincible_until = current_time + PLAYER_INVINCIBLE_TIME
        if self.hp <= 0:
            self.hp = 0
            self.alive = False
        return True

    def get_exhaust_positions(self):
        if not self.alive:
            return []
        return [
            (self.rect.centerx - 8, self.rect.bottom),
            (self.rect.centerx + 8, self.rect.bottom),
        ]

    def draw(self, screen: pygame.Surface):
        if not self.alive:
            return
        now = pygame.time.get_ticks()
        if now < self.invincible_until and (now // 80) % 2 == 0:
            return
        screen.blit(self.image, self.rect)


# ============================================================
#  Enemy
# ============================================================
class Enemy(pygame.sprite.Sprite):
    def __init__(self, sprite_sheet: pygame.Surface):
        super().__init__()
        self.image = sprite_sheet
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(10, SCREEN_WIDTH - self.rect.width - 10)
        self.rect.y = -self.rect.height
        self.speed_y = random.uniform(ENEMY_SPEED_MIN, ENEMY_SPEED_MAX)
        self.wobble_amp = random.uniform(0.3, 1.2)
        self.wobble_offset = random.uniform(0, 2 * math.pi)
        self.start_x = float(self.rect.x)

    def update(self):
        self.rect.y += self.speed_y
        self.wobble_offset += 0.03
        self.rect.x = self.start_x + math.sin(self.wobble_offset) * self.wobble_amp

    def off_screen(self) -> bool:
        return self.rect.top > SCREEN_HEIGHT


# ============================================================
#  Boss
# ============================================================
class Boss(pygame.sprite.Sprite):
    def __init__(self, sprite_sheet: pygame.Surface, bullet_img: pygame.Surface):
        super().__init__()
        self.image = sprite_sheet
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(20, SCREEN_WIDTH - self.rect.width - 20)
        self.rect.y = -self.rect.height

        self.hp = BOSS_HP
        self.max_hp = BOSS_HP

        self.speed_y = BOSS_SPEED_Y
        self.speed_x = BOSS_SPEED_X
        self.direction = random.choice([-1, 1])
        self.entered = False
        self.wobble_offset = random.uniform(0, 2 * math.pi)

        self.last_shot = 0
        self.bullet_img = bullet_img

    def update(self, current_time, player=None, enemy_bullets_group=None):
        # Phase 1: enter from top
        if not self.entered:
            self.rect.y += self.speed_y
            if self.rect.y >= BOSS_ENTER_Y:
                self.entered = True
        # Phase 2: side-to-side movement
        else:
            self.wobble_offset += 0.02
            self.rect.x += self.speed_x * self.direction
            if self.rect.right >= SCREEN_WIDTH - 10:
                self.direction = -1
            elif self.rect.left <= 10:
                self.direction = 1
            wobble_dx = math.sin(self.wobble_offset) * 1.5
            self.rect.x += wobble_dx

        # Shooting
        if self.entered and enemy_bullets_group is not None and player is not None and player.alive:
            self._shoot(current_time, enemy_bullets_group)

    def _shoot(self, current_time, enemy_bullets_group):
        if current_time - self.last_shot < BOSS_SHOOT_COOLDOWN:
            return
        self.last_shot = current_time
        for offset in [-self.rect.width // 4, self.rect.width // 4]:
            bullet = Bullet(
                self.bullet_img,
                self.rect.centerx + offset,
                self.rect.bottom - 10,
                ENEMY_BULLET_SPEED,
                friendly=False,
            )
            enemy_bullets_group.add(bullet)

    def hit(self, damage):
        self.hp -= damage
        return self.hp <= 0


# ============================================================
#  Bullet
# ============================================================
class Bullet(pygame.sprite.Sprite):
    def __init__(self, sprite_sheet: pygame.Surface, x, y, speed_y, friendly=True):
        super().__init__()
        self.image = sprite_sheet
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.speed_y = speed_y
        self.friendly = friendly

    def update(self):
        self.rect.y += self.speed_y
        if self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT:
            self.kill()


# ============================================================
#  Trail particle (afterburner)
# ============================================================
class TrailParticle(pygame.sprite.Sprite):
    def __init__(self, image: pygame.Surface, x, y):
        super().__init__()
        self.base_image = image
        self.image = image.copy()
        self.rect = self.image.get_rect(center=(x, y))
        self.speed_y = random.uniform(0.5, 2.0)
        self.lifetime = TRAIL_LIFETIME
        self.age = 0

    def update(self):
        self.age += 1
        self.rect.y += self.speed_y
        alpha = int(255 * (1 - self.age / self.lifetime))
        if alpha > 0:
            self.image = self.base_image.copy()
            self.image.set_alpha(alpha)
            scale = 1.0 - (self.age / self.lifetime) * 0.6
            nw = max(1, int(self.rect.width * scale))
            nh = max(1, int(self.rect.height * scale))
            self.image = pygame.transform.scale(self.image, (nw, nh))
        if self.age >= self.lifetime:
            self.kill()


# ============================================================
#  Explosion
# ============================================================
class Explosion(pygame.sprite.Sprite):
    def __init__(self, frames: list[pygame.Surface], center_x, center_y):
        super().__init__()
        self.frames = frames
        self.frame_index = 0
        self.image = frames[0]
        self.rect = self.image.get_rect()
        self.rect.center = (center_x, center_y)
        self.animation_speed = 0.4

    def update(self):
        self.frame_index += self.animation_speed
        if self.frame_index >= len(self.frames):
            self.kill()
        else:
            self.image = self.frames[int(self.frame_index)]


# ============================================================
#  Floating score/damage text
# ============================================================
class FloatingText:
    def __init__(self, x, y, text, font, color, lifetime=45):
        self.x = x
        self.y = y
        self.text = text
        self.font = font
        self.color = color
        self.lifetime = lifetime
        self.age = 0

    def update(self):
        self.age += 1
        self.y -= 1.2

    def draw(self, screen):
        alpha = max(0, 255 * (1 - self.age / self.lifetime))
        surf = self.font.render(self.text, True, self.color)
        surf.set_alpha(int(alpha))
        screen.blit(surf, (self.x - surf.get_width() // 2, self.y))

    @property
    def dead(self):
        return self.age >= self.lifetime


# ============================================================
#  Main game controller
# ============================================================
class Game:
    STATE_TITLE = "title"
    STATE_PLAYING = "playing"
    STATE_PAUSED = "paused"
    STATE_GAME_OVER = "game_over"

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Plane War — Arcade Shooter")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 52)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 22)
        self.font_title = pygame.font.Font(None, 72)

        # Assets
        self.player_img = generate_player_plane()
        self.enemy_img = generate_enemy_plane()
        self.boss_img = generate_boss_plane()
        self.bullet_img = generate_bullet(player=True)
        self.enemy_bullet_img = generate_bullet(player=False, large=True)
        self.explosion_frames = generate_explosion_frames(num_frames=16, num_particles=50)
        self.boss_explosion_frames = generate_boss_explosion_frames()
        self.trail_img = generate_trail_particle()

        # Sprite groups
        self.player = Player(self.player_img)
        self.enemies = pygame.sprite.Group()
        self.bosses = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()
        self.trails = pygame.sprite.Group()

        # State
        self.starfield = Starfield()
        self.score = 0
        self.last_enemy_spawn = 0
        self.last_boss_spawn = 0
        self.enemy_spawn_interval = ENEMY_SPAWN_INTERVAL_INITIAL
        self.next_boss_interval = random.randint(BOSS_SPAWN_INTERVAL_MIN, BOSS_SPAWN_INTERVAL_MAX)
        self.state = self.STATE_TITLE
        self.floating_texts = []

        # Title screen blink counter
        self._title_blink = 0

    # ---- Main loop ---------------------------------------------------------
    def run(self):
        while True:
            dt = self.clock.tick(FPS)
            current_time = pygame.time.get_ticks()

            self._handle_events()

            if self.state == self.STATE_PLAYING:
                self._update(current_time)
            elif self.state == self.STATE_TITLE:
                self.starfield.update()
                self._title_blink += 1

            self._draw()
            pygame.display.flip()

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

                # Title screen: any key to start
                if self.state == self.STATE_TITLE:
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                        self.state = self.STATE_PLAYING
                    else:
                        self.state = self.STATE_PLAYING

                # Playing: pause
                elif self.state == self.STATE_PLAYING:
                    if event.key == pygame.K_p:
                        self.state = self.STATE_PAUSED

                # Paused: resume
                elif self.state == self.STATE_PAUSED:
                    if event.key == pygame.K_p:
                        self.state = self.STATE_PLAYING

                # Game over: restart
                elif self.state == self.STATE_GAME_OVER:
                    if event.key == pygame.K_r:
                        self._restart()

    def _restart(self):
        self.player = Player(self.player_img)
        self.enemies.empty()
        self.bosses.empty()
        self.bullets.empty()
        self.enemy_bullets.empty()
        self.explosions.empty()
        self.trails.empty()
        self.floating_texts.clear()
        self.score = 0
        self.last_enemy_spawn = 0
        self.last_boss_spawn = 0
        self.enemy_spawn_interval = ENEMY_SPAWN_INTERVAL_INITIAL
        self.next_boss_interval = random.randint(BOSS_SPAWN_INTERVAL_MIN, BOSS_SPAWN_INTERVAL_MAX)
        self.state = self.STATE_PLAYING

    # ---- Game logic update --------------------------------------------------
    def _update(self, current_time):
        keys = pygame.key.get_pressed()

        self.starfield.update()
        self.player.update(keys, current_time, self.bullets, self.bullet_img)

        # Spawn afterburner trails
        if self.player.alive and self.trail_img:
            for ex_x, ex_y in self.player.get_exhaust_positions():
                trail = TrailParticle(self.trail_img, ex_x, ex_y)
                self.trails.add(trail)

        # Spawn enemies
        if current_time - self.last_enemy_spawn > self.enemy_spawn_interval:
            self._spawn_enemy()
            self.last_enemy_spawn = current_time

        # Spawn bosses
        if (current_time - self.last_boss_spawn > self.next_boss_interval
                and len(self.bosses) < BOSS_MAX_COUNT):
            self._spawn_boss()
            self.last_boss_spawn = current_time
            self.next_boss_interval = random.randint(
                BOSS_SPAWN_INTERVAL_MIN, BOSS_SPAWN_INTERVAL_MAX
            )

        self.enemies.update()
        self.bosses.update(current_time, self.player, self.enemy_bullets)
        self.bullets.update()
        self.enemy_bullets.update()
        self.explosions.update()
        self.trails.update()

        # Trail cap for performance
        trail_list = list(self.trails)
        if len(trail_list) > TRAIL_MAX_COUNT:
            for old in trail_list[:len(trail_list) - 50]:
                old.kill()

        # Remove off-screen enemies
        for enemy in list(self.enemies):
            if enemy.off_screen():
                enemy.kill()

        # Update floating texts
        for ft in self.floating_texts:
            ft.update()
        self.floating_texts = [ft for ft in self.floating_texts if not ft.dead]

        # === Collision: bullets vs bosses ===
        boss_hits = pygame.sprite.groupcollide(self.bosses, self.bullets, False, True)
        for boss, bullets_hit in boss_hits.items():
            for _ in bullets_hit:
                dead = boss.hit(BOSS_DAMAGE_PER_HIT)
                if dead:
                    self.explosions.add(Explosion(
                        self.boss_explosion_frames,
                        boss.rect.centerx, boss.rect.centery
                    ))
                    boss.kill()
                    self.score += BOSS_SCORE
                    self.floating_texts.append(FloatingText(
                        boss.rect.centerx, boss.rect.y,
                        f"+{BOSS_SCORE} BOSS!", self.font_medium, ORANGE, lifetime=60
                    ))
                break

        # === Collision: bullets vs enemies ===
        hits = pygame.sprite.groupcollide(self.enemies, self.bullets, False, True)
        for enemy, bullets_hit in hits.items():
            for _ in bullets_hit:
                self.explosions.add(Explosion(self.explosion_frames,
                                              enemy.rect.centerx, enemy.rect.centery))
                enemy.kill()
                self.score += ENEMY_SCORE
                self.floating_texts.append(FloatingText(
                    enemy.rect.centerx, enemy.rect.y,
                    f"+{ENEMY_SCORE}", self.font_small, YELLOW
                ))
                break

        # === Collision: enemy bullets vs player ===
        if self.player.alive:
            now = pygame.time.get_ticks()
            bullet_hits = pygame.sprite.spritecollide(self.player, self.enemy_bullets, True)
            for bullet in bullet_hits:
                was_hit = self.player.hit_from_bullet(now, ENEMY_BULLET_DAMAGE)
                if was_hit:
                    self.floating_texts.append(FloatingText(
                        self.player.rect.centerx, self.player.rect.centery,
                        f"-{ENEMY_BULLET_DAMAGE}", self.font_small, RED
                    ))
                if not self.player.alive:
                    self.explosions.add(Explosion(
                        self.explosion_frames,
                        self.player.rect.centerx, self.player.rect.centery
                    ))
                    self.state = self.STATE_GAME_OVER
                    break

        # === Collision: enemies vs player ===
        if self.player.alive:
            now = pygame.time.get_ticks()
            hit_enemies = pygame.sprite.spritecollide(self.player, self.enemies, True)
            for enemy in hit_enemies:
                self.explosions.add(Explosion(self.explosion_frames,
                                              enemy.rect.centerx, enemy.rect.centery))
                was_hit = self.player.hit(now)
                if was_hit:
                    self.floating_texts.append(FloatingText(
                        self.player.rect.centerx, self.player.rect.centery,
                        f"-{PLAYER_DAMAGE} HP", self.font_small, RED
                    ))
                if not self.player.alive:
                    self.explosions.add(Explosion(
                        self.explosion_frames,
                        self.player.rect.centerx, self.player.rect.centery
                    ))
                    self.state = self.STATE_GAME_OVER
                    break

        # === Collision: boss vs player (boss not destroyed) ===
        if self.player.alive:
            now = pygame.time.get_ticks()
            boss_collisions = pygame.sprite.spritecollide(self.player, self.bosses, False)
            for boss in boss_collisions:
                was_hit = self.player.hit(now)
                if was_hit:
                    self.floating_texts.append(FloatingText(
                        self.player.rect.centerx, self.player.rect.centery,
                        f"-{PLAYER_DAMAGE}", self.font_small, RED
                    ))
                if not self.player.alive:
                    self.explosions.add(Explosion(
                        self.explosion_frames,
                        self.player.rect.centerx, self.player.rect.centery
                    ))
                    self.state = self.STATE_GAME_OVER
                    break

        # Difficulty scaling
        self.enemy_spawn_interval = max(
            ENEMY_SPAWN_INTERVAL_MIN,
            ENEMY_SPAWN_INTERVAL_INITIAL - (self.score // 100) * 50
        )

    def _spawn_enemy(self):
        enemy = Enemy(self.enemy_img)
        self.enemies.add(enemy)

    def _spawn_boss(self):
        boss = Boss(self.boss_img, self.enemy_bullet_img)
        self.bosses.add(boss)
        self.floating_texts.append(FloatingText(
            SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3,
            "WARNING: BOSS!", self.font_large, RED, lifetime=80
        ))

    # ---- Drawing -------------------------------------------------------------
    def _draw(self):
        self.screen.fill(BLACK)
        self.starfield.draw(self.screen)

        if self.state == self.STATE_TITLE:
            self._draw_title()
        elif self.state == self.STATE_PLAYING:
            self._draw_playing()
        elif self.state == self.STATE_PAUSED:
            self._draw_playing()
            self._draw_pause_overlay()
        elif self.state == self.STATE_GAME_OVER:
            self._draw_playing()
            self._draw_game_over_overlay()

    def _draw_title(self):
        """Draw title screen"""
        # Title
        title = self.font_title.render("PLANE WAR", True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 - 20))
        self.screen.blit(title, title_rect)

        subtitle = self.font_small.render("Arcade Shooter", True, CYAN)
        sub_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 + 36))
        self.screen.blit(subtitle, sub_rect)

        # Watermark — styled developer credit
        self._draw_watermark()

        # Controls
        y0 = SCREEN_HEIGHT // 2 + 30
        controls = [
            ("← ↑ ↓ →  /  WASD", "Move"),
            ("[Space]", "Fire"),
            ("[P]", "Pause"),
            ("[Esc]", "Quit"),
        ]
        for i, (key_text, action) in enumerate(controls):
            y = y0 + i * 36
            kt = self.font_small.render(key_text, True, YELLOW)
            ac = self.font_small.render(f"  ——  {action}", True, GRAY)
            self.screen.blit(kt, (SCREEN_WIDTH // 2 - 90, y))
            self.screen.blit(ac, (SCREEN_WIDTH // 2 + 30, y))

        # Blinking prompt
        if (self._title_blink // 40) % 2 == 0:
            hint = self.font_medium.render("Press Any Key to Start", True, WHITE)
            hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 80))
            self.screen.blit(hint, hint_rect)

    def _draw_watermark(self):
        """Draw a stylish developer watermark on the title screen."""
        text = "DEVELOPED BY WILLIAM DU"
        font = pygame.font.Font(None, 18)

        # Subtle pulse based on blink counter
        pulse = 0.75 + 0.25 * math.sin(self._title_blink * 0.04)
        base_alpha = int(180 * pulse)

        y = SCREEN_HEIGHT - 40
        cx = SCREEN_WIDTH // 2

        # Decorative line with dot separators
        line_width = 80
        line_y = y - 10
        dot_radius = 2

        # Left line + dot
        pygame.draw.line(self.screen, (120, 130, 150),
                         (cx - line_width - 30, line_y),
                         (cx - line_width // 2 - 12, line_y), 1)
        pygame.draw.circle(self.screen, (160, 180, 210),
                           (cx - line_width // 2 - 6, line_y), dot_radius)
        pygame.draw.line(self.screen, (180, 190, 210),
                         (cx - line_width // 2, line_y),
                         (cx - 16, line_y), 1)

        # Right line + dot
        pygame.draw.line(self.screen, (180, 190, 210),
                         (cx + 16, line_y),
                         (cx + line_width // 2, line_y), 1)
        pygame.draw.circle(self.screen, (160, 180, 210),
                           (cx + line_width // 2 + 6, line_y), dot_radius)
        pygame.draw.line(self.screen, (120, 130, 150),
                         (cx + line_width // 2 + 12, line_y),
                         (cx + line_width + 30, line_y), 1)

        # Main watermark text with layered rendering for glow
        text_surf = font.render(text, True, WHITE)
        text_rect = text_surf.get_rect(center=(cx, y))

        # Outer glow (larger, faint)
        glow_surf = font.render(text, True, (140, 160, 200))
        glow_surf.set_alpha(int(base_alpha * 0.3))
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            self.screen.blit(glow_surf, text_rect.move(ox, oy))

        # Main text
        main_surf = font.render(text, True, (210, 220, 240))
        main_surf.set_alpha(base_alpha)
        self.screen.blit(main_surf, text_rect)

    def _draw_playing(self):
        self.trails.draw(self.screen)
        self.player.draw(self.screen)
        self.enemies.draw(self.screen)
        self.bosses.draw(self.screen)
        self.bullets.draw(self.screen)
        self.enemy_bullets.draw(self.screen)
        self.explosions.draw(self.screen)
        for ft in self.floating_texts:
            ft.draw(self.screen)
        self._draw_hud()

    def _draw_pause_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(150)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))

        pause_text = self.font_large.render("PAUSED", True, WHITE)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 10))
        self.screen.blit(pause_text, pause_rect)

        hint = self.font_small.render("Press [P] to Resume", True, GRAY)
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 36))
        self.screen.blit(hint, hint_rect)

    def _draw_game_over_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(185)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))

        title = self.font_large.render("GAME OVER", True, RED)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
        self.screen.blit(title, title_rect)

        score_line = self.font_medium.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = score_line.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 18))
        self.screen.blit(score_line, score_rect)

        restart = self.font_small.render("Press [R] to Restart  |  [Esc] to Quit", True, GRAY)
        restart_rect = restart.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 36))
        self.screen.blit(restart, restart_rect)

    def _draw_hud(self):
        # Score panel
        score_bg = pygame.Surface((190, 32))
        score_bg.set_colorkey((0, 0, 0))
        score_bg.set_alpha(120)
        score_bg.fill((20, 20, 30))
        self.screen.blit(score_bg, (8, 6))

        score_text = self.font_medium.render(f"SCORE: {self.score}", True, WHITE)
        self.screen.blit(score_text, (14, 10))

        # HP bar
        bar_x, bar_y = 14, 44
        bar_w, bar_h = 160, 18
        hp_ratio = self.player.hp / PLAYER_MAX_HP

        pygame.draw.rect(self.screen, DARK_GRAY, (bar_x, bar_y, bar_w, bar_h))
        pygame.draw.rect(self.screen, WHITE, (bar_x, bar_y, bar_w, bar_h), width=2)

        if hp_ratio > 0:
            fill_w = int((bar_w - 4) * hp_ratio)
            fill_h = bar_h - 4
            if hp_ratio > 0.5:
                grad_color = (50, 220, 50)
            elif hp_ratio > 0.25:
                grad_color = (220, 220, 50)
            else:
                grad_color = (220, 50, 50)
            # Gradient effect with 3 segments
            for i in range(3):
                seg_w = fill_w // 3
                seg_x = bar_x + 2 + i * seg_w
                if i == 0:
                    sc = tuple(max(0, c - 80) for c in grad_color)
                elif i == 1:
                    sc = tuple(max(0, c - 30) for c in grad_color)
                else:
                    sc = grad_color
                pygame.draw.rect(self.screen, sc, (seg_x, bar_y + 2, seg_w, fill_h))
            remainder = fill_w - (fill_w // 3) * 3
            if remainder > 0:
                pygame.draw.rect(self.screen, grad_color,
                                 (bar_x + 2 + (fill_w // 3) * 3, bar_y + 2, remainder, fill_h))

        hp_text = self.font_small.render(f"HP {self.player.hp}/{PLAYER_MAX_HP}",
                                         True, WHITE)
        self.screen.blit(hp_text, (bar_x + bar_w + 14, bar_y))

        # Boss HP bars
        boss_bar_y = 68
        for i, boss in enumerate(self.bosses):
            bb_x, bb_y = 14, boss_bar_y + i * 22
            bb_w, bb_h = 156, 14

            label = self.font_small.render(f"BOSS {i+1}:", True, RED)
            self.screen.blit(label, (bb_x, bb_y))

            boss_ratio = boss.hp / boss.max_hp
            pygame.draw.rect(self.screen, DARK_GRAY, (bb_x + 60, bb_y + 2, bb_w - 60, bb_h))
            if boss_ratio > 0:
                pygame.draw.rect(self.screen, (200, 50, 50),
                                 (bb_x + 62, bb_y + 4,
                                  int((bb_w - 64) * boss_ratio), bb_h - 4))
            pygame.draw.rect(self.screen, WHITE, (bb_x + 60, bb_y + 2, bb_w - 60, bb_h), width=1)


# ============================================================
#  Entry point
# ============================================================
def main():
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
