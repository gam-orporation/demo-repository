from collections import deque
import math
import random
import arcade
from PIL import Image
from config import ASSETS_DIR, COLS, DUNGEON_ASSETS, ENEMY_ARCHETYPES, ROWS
from tiles import is_clear_area, load_tex, tile_to_world


def find_safe_tile(room, start_r: int, start_c: int):
    visited = set()
    q = deque([(start_r, start_c)])
    fallback = None
    while q:
        r, c = q.popleft()
        if (r, c) in visited:
            continue
        visited.add((r, c))
        if 0 <= r < ROWS and 0 <= c < COLS and room[r][c] == ".":
            if fallback is None:
                fallback = (r, c)
            if is_clear_area(room, r, c, radius=1):
                return r, c
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < ROWS and 0 <= nc < COLS and (nr, nc) not in visited:
                q.append((nr, nc))
    return fallback if fallback is not None else (ROWS // 2, COLS // 2)


def _load_enemy_frames(kind: str):
    cfg = ENEMY_ARCHETYPES.get(kind, ENEMY_ARCHETYPES["skeleton1"])
    base_idle = DUNGEON_ASSETS / "2" / "Character_animation" / "monsters_idle"
    candidates = [
        (base_idle / cfg["folder"] / "v1", cfg["prefix"]),
        (base_idle / cfg["fallback_folder"] / "v1", cfg["fallback_prefix"]),
        (base_idle / "skeleton1" / "v1", "skeleton_v1_"),
    ]
    for folder, prefix in candidates:
        frames = [arcade.load_texture(str(folder / f"{prefix}{i}.png")) for i in range(1, 5) if (folder / f"{prefix}{i}.png").exists()]
        if frames:
            return frames
    return [arcade.Texture(Image.new("RGBA", (16, 16), (200, 80, 80, 255)))]


class Torch(arcade.Sprite):
    def __init__(self, x: float, y: float):
        super().__init__(scale=2.0)
        torch_dir = DUNGEON_ASSETS / "2" / "items and trap_animation" / "torch"
        self.frames = [load_tex(torch_dir / f"torch_{i}.png") for i in range(1, 5)]
        self.texture = self.frames[0]
        self.center_x, self.center_y = x, y
        self.timer = 0.0
        self.idx = 0

    def update_torch(self, dt: float):
        self.timer += dt
        if self.timer >= 0.16:
            self.timer = 0.0
            self.idx = (self.idx + 1) % len(self.frames)
            self.texture = self.frames[self.idx]


class Chest(arcade.Sprite):
    def __init__(self, x: float, y: float):
        super().__init__(scale=2.2)
        chest_dir = DUNGEON_ASSETS / "2" / "items and trap_animation" / "chest"
        self.closed_frames = [load_tex(chest_dir / f"chest_{i}.png") for i in range(1, 5)]
        self.open_frames = [load_tex(chest_dir / f"chest_open_{i}.png") for i in range(1, 5)]
        self.opened = False
        self.timer = 0.0
        self.frame_idx = 0
        self.center_x, self.center_y = x, y
        self.texture = self.closed_frames[0]

    def update_chest(self, dt: float):
        self.timer += dt
        if self.timer >= 0.2:
            self.timer = 0.0
            frames = self.open_frames if self.opened else self.closed_frames
            self.frame_idx = (self.frame_idx + 1) % len(frames)
            self.texture = frames[self.frame_idx]


class Enemy(arcade.Sprite):
    def __init__(self, walls, room, kind="skeleton1", is_boss=False, floor_scale=1.0):
        cfg = ENEMY_ARCHETYPES.get(kind, ENEMY_ARCHETYPES["skeleton1"])
        super().__init__(scale=cfg["scale"] * (1.45 if is_boss else 1.0))

        self.kind = kind
        self.ai = cfg["ai"]
        self.is_boss = is_boss

        hp_mult = 3.8 if is_boss else (1.0 + (floor_scale - 1.0) * 0.25)
        dmg_mult = 1.65 if is_boss else (1.0 + (floor_scale - 1.0) * 0.12)

        self.max_health = int(cfg["hp"] * hp_mult)
        self.health = self.max_health
        self.damage = int(cfg["damage"] * dmg_mult)
        self.speed = cfg["speed"] * (0.92 if is_boss else 1.0)
        self.attack_cooldown = cfg["attack_cooldown"] * (0.85 if is_boss else 1.0)
        self.lifesteal = cfg["lifesteal"]
        self.base_tint = (255, 130, 130) if is_boss else cfg["tint"]

        self.damagetimer = self.attack_cooldown
        self.hit_flash = 0.0
        self.phase_timer = random.uniform(0.0, 6.28)
        self.look_left = False
        self.frame_num = 0
        self.anim_timer = 0.0

        self.frames_right = _load_enemy_frames(kind)
        self.frames_left = [t.flip_horizontally() for t in self.frames_right]
        self.texture = self.frames_right[0]
        self.color = self.base_tint

        candidates = [
            (r, c)
            for r in range(2, ROWS - 2)
            for c in range(2, COLS - 2)
            if room[r][c] == "." and abs(c - COLS // 2) > 3 and is_clear_area(room, r, c, radius=1)
        ]
        sr, sc = random.choice(candidates) if candidates else find_safe_tile(room, ROWS // 2, COLS // 2)
        self.center_x, self.center_y = tile_to_world(sr, sc)
        self.physics = arcade.PhysicsEngineSimple(self, walls)

    def update_enemy(self, dt, player_x, player_y, player_list):
        self.damagetimer += dt
        self.phase_timer += dt

        self.color = (255, 70, 70) if self.hit_flash > 0 else self.base_tint
        if self.hit_flash > 0:
            self.hit_flash = max(0.0, self.hit_flash - dt)

        vx = player_x - self.center_x
        vy = player_y - self.center_y
        dist = math.hypot(vx, vy) or 1.0
        nx, ny = vx / dist, vy / dist
        move_speed = self.speed

        if self.ai == "swarm":
            perp_x, perp_y = -ny, nx
            wave = math.sin(self.phase_timer * 7.5) * 0.45
            nx, ny = nx + perp_x * wave, ny + perp_y * wave
            nlen = math.hypot(nx, ny) or 1.0
            nx, ny = nx / nlen, ny / nlen
            if dist < 240 and (self.phase_timer % 2.4) < 0.45:
                move_speed *= 1.45
        elif self.ai == "brute" and dist < 130:
            move_speed *= 1.15
        elif self.ai == "vampire":
            perp_x, perp_y = -ny, nx
            wave = math.cos(self.phase_timer * 3.0) * 0.28
            nx, ny = nx + perp_x * wave, ny + perp_y * wave
            nlen = math.hypot(nx, ny) or 1.0
            nx, ny = nx / nlen, ny / nlen

        self.change_x = nx * move_speed * dt
        self.change_y = ny * move_speed * dt
        self.physics.update()

        if nx < -0.05:
            self.look_left = True
        elif nx > 0.05:
            self.look_left = False

        anim_step = 0.24 if self.ai in ("tank", "brute") else (0.11 if self.ai == "swarm" else 0.16)
        self.anim_timer += dt
        if self.anim_timer >= anim_step:
            self.anim_timer = 0.0
            self.frame_num = (self.frame_num + 1) % len(self.frames_right)
        self.texture = self.frames_left[self.frame_num] if self.look_left else self.frames_right[self.frame_num]

        if self.damagetimer >= self.attack_cooldown:
            hits = arcade.check_for_collision_with_list(self, player_list)
            if hits:
                self.damagetimer = 0.0
                for player in hits:
                    player.health = max(0, player.health - self.damage)
                    if self.lifesteal > 0:
                        self.health = min(self.max_health, self.health + max(1, int(self.damage * self.lifesteal)))


class Player(arcade.Sprite):
    def __init__(self, x, y, health, max_health, mana, max_mana):
        super().__init__(scale=1.8)
        self.dash_cooldown = 0.0
        self.is_dash_progress = False
        self.dash_progress = 0.0
        self.strength = 1
        self.agility = 1
        self.intelligence = 1
        self.center_x, self.center_y = x, y

        self.max_health = max_health + self.strength * 2
        self.health = min(health, self.max_health)
        self.max_mana = max_mana + self.intelligence * 2
        self.mana = min(mana, self.max_mana)
        self.mana_regen = 1.0 + self.intelligence * 0.2
        self.speed = 215 + self.agility * 2
        self.look_left = False

        frames_dir = ASSETS_DIR / "frames"
        self.idle_right = load_tex(frames_dir / "row_1_frame_1.png")
        self.walk_right = [load_tex(frames_dir / f"row_2_frame_{i}.png") for i in range(1, 9)]
        self.dash_right = [load_tex(frames_dir / f"row_9_frame_{i}.png") for i in range(1, 11)]

        self.idle_left = self.idle_right.flip_horizontally()
        self.walk_left = [t.flip_horizontally() for t in self.walk_right]
        self.dash_left = [t.flip_horizontally() for t in self.dash_right]

        self.texture = self.idle_right
        self.frame_num = 0
        self.dash_frame_num = 0
        self.timer = 0.0

    def move(self, dt, keys):
        dx = dy = 0.0
        self.dash_cooldown += dt
        self.mana = min(self.max_mana, self.mana + self.mana_regen * dt)

        if arcade.key.LSHIFT in keys and self.dash_cooldown >= 2.0 and not self.is_dash_progress:
            self.dash_cooldown = 0.0
            self.is_dash_progress = True
            self.dash_progress = 0.0

        if not self.is_dash_progress:
            if arcade.key.A in keys:
                dx -= 1.0
            if arcade.key.D in keys:
                dx += 1.0
            if arcade.key.W in keys:
                dy += 1.0
            if arcade.key.S in keys:
                dy -= 1.0
            if dx and dy:
                dx *= 0.707
                dy *= 0.707
            if dx < 0:
                self.look_left = True
            elif dx > 0:
                self.look_left = False
            self.change_x = dx * self.speed * dt
            self.change_y = dy * self.speed * dt
        elif self.dash_progress < 0.25:
            dash_dx = (-1.0 if arcade.key.A in keys else 0.0) + (1.0 if arcade.key.D in keys else 0.0)
            dash_dy = (-1.0 if arcade.key.S in keys else 0.0) + (1.0 if arcade.key.W in keys else 0.0)
            if dash_dx == 0 and dash_dy == 0:
                dash_dx = -1.0 if self.look_left else 1.0
            if dash_dx and dash_dy:
                dash_dx *= 0.707
                dash_dy *= 0.707
            self.change_x = dash_dx * 2.8 * self.speed * dt
            self.change_y = dash_dy * 2.8 * self.speed * dt
            self.dash_progress += dt
        else:
            self.is_dash_progress = False
            self.dash_progress = 0.0
            self.change_x = self.change_y = 0.0

        is_moving = (dx != 0) or (dy != 0)
        self.timer += dt
        if is_moving:
            if self.timer >= 0.1:
                self.timer = 0.0
                self.frame_num = (self.frame_num + 1) % len(self.walk_right)
            self.texture = self.walk_left[self.frame_num] if self.look_left else self.walk_right[self.frame_num]
        elif self.is_dash_progress:
            if self.timer >= 0.08:
                self.timer = 0.0
                self.dash_frame_num = (self.dash_frame_num + 1) % len(self.dash_right)
            self.texture = self.dash_left[self.dash_frame_num] if self.look_left else self.dash_right[self.dash_frame_num]
        else:
            self.frame_num = 0
            self.texture = self.idle_left if self.look_left else self.idle_right
