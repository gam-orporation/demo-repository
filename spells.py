import math
import arcade
from PIL import Image
from config import ASSETS_DIR, COLS, ROWS, TILE

MAGIC_DIR = ASSETS_DIR / "magic"
ICONS_PATH = MAGIC_DIR / "hud_icons.jpeg"
SHEET_PATH = MAGIC_DIR / "spell_sheet.jpeg"

SPELLS_INFO = {
    "fireball": {"key": arcade.key.KEY_1, "mana": 20, "damage": 45, "speed": 430, "cooldown": 0.42, "radius": 30, "slot_index": 0},
    "lightning": {"key": arcade.key.KEY_2, "mana": 28, "damage": 60, "speed": 580, "cooldown": 0.6, "radius": 34, "slot_index": 1},
    "ice_spike": {"key": arcade.key.KEY_3, "mana": 18, "damage": 35, "speed": 500, "cooldown": 0.38, "radius": 28, "slot_index": 2},
}

SPELL_SCALE = {"fireball": 1.35, "lightning": 1.45, "ice_spike": 1.3}
SPELL_FPS = {"fireball": 0.055, "lightning": 0.045, "ice_spike": 0.06}


def cut_bg(img, limit=46):
    out = img.convert("RGBA")
    px = out.load()
    w, h = out.size
    for y in range(h):
        for x in range(w):
            r, g, b, _ = px[x, y]
            if max(r, g, b) < limit:
                px[x, y] = (0, 0, 0, 0)
    return out


def load_spell_icons(size=44):
    sheet = Image.open(ICONS_PATH).convert("RGBA")
    w, h = sheet.size
    boxes = {
        "fireball": (int(w * 0.04), int(h * 0.34), int(w * 0.33), int(h * 0.67)),
        "lightning": (int(w * 0.355), int(h * 0.34), int(w * 0.645), int(h * 0.67)),
        "ice_spike": (int(w * 0.67), int(h * 0.34), int(w * 0.96), int(h * 0.67)),
    }
    res = {}
    for name, box in boxes.items():
        part = sheet.crop(box).resize((size, size), Image.Resampling.LANCZOS)
        res[name] = arcade.Texture(part)
    return res


def load_spell_frames():
    sheet = Image.open(SHEET_PATH).convert("RGBA")
    w, h = sheet.size
    rows = {
        "fireball": (int(h * 0.16), int(h * 0.37)),
        "lightning": (int(h * 0.48), int(h * 0.69)),
        "ice_spike": (int(h * 0.80), int(h * 0.99)),
    }
    edges = [
        int(w * 0.038),
        int(w * 0.195),
        int(w * 0.355),
        int(w * 0.515),
        int(w * 0.675),
        int(w * 0.835),
        int(w * 0.965),
    ]
    res = {k: [] for k in rows}
    for name, (y0, y1) in rows.items():
        for i in range(6):
            part = sheet.crop((edges[i] + 4, y0 + 4, edges[i + 1] - 4, y1 - 4))
            part = cut_bg(part)
            box = part.getbbox()
            if box:
                part = part.crop(box)
            frame = Image.new("RGBA", (92, 62), (0, 0, 0, 0))
            part.thumbnail((84, 56), Image.Resampling.LANCZOS)
            frame.paste(part, ((92 - part.width) // 2, (62 - part.height) // 2), part)
            res[name].append(arcade.Texture(frame))
    return res


class SpellProjectile(arcade.Sprite):
    def __init__(self, name, x, y, dx, dy, frames):
        cfg = SPELLS_INFO[name]
        self.base_scale = SPELL_SCALE[name]
        super().__init__(frames[0], scale=self.base_scale)
        self.spell_name = name
        self.frames = frames
        self.idx = 0
        self.timer = 0.0
        self.age = 0.0
        self.life = 1.65
        self.damage = cfg["damage"]
        self.radius = cfg["radius"]
        self.center_x = x
        self.center_y = y

        dist = math.hypot(dx, dy)
        if dist < 1e-4:
            dx, dy = 1.0, 0.0
        else:
            dx /= dist
            dy /= dist

        self.vx = dx * cfg["speed"]
        self.vy = dy * cfg["speed"]
        self.angle = -math.degrees(math.atan2(dy, dx))

    def update_spell(self, dt, enemies, room):
        self.life -= dt
        self.age += dt
        self.center_x += self.vx * dt
        self.center_y += self.vy * dt

        freq = 36.0 if self.spell_name == "lightning" else 20.0
        amp = 0.16 if self.spell_name == "lightning" else 0.11
        self.scale = self.base_scale * (1.0 + amp * math.sin(self.age * freq))

        self.timer += dt
        if self.timer >= SPELL_FPS[self.spell_name]:
            self.timer = 0.0
            self.idx = (self.idx + 1) % len(self.frames)
            self.texture = self.frames[self.idx]

        col = int(self.center_x // TILE)
        row = ROWS - 1 - int(self.center_y // TILE)
        if not (0 <= row < ROWS and 0 <= col < COLS) or room[row][col] == "#":
            return True

        for mob in list(enemies):
            if math.hypot(mob.center_x - self.center_x, mob.center_y - self.center_y) <= self.radius + 20:
                mob.health -= self.damage
                mob.hit_flash = 0.18
                return True

        return self.life <= 0
