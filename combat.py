import arcade
from PIL import Image
from config import COLS, DUNGEON_ASSETS, ROWS, TILE
from tiles import trim_transparent


def has_line_of_sight(room, x0: float, y0: float, x1: float, y1: float) -> bool:
    c0, r0 = int(x0 // TILE), ROWS - 1 - int(y0 // TILE)
    c1, r1 = int(x1 // TILE), ROWS - 1 - int(y1 // TILE)

    dc = abs(c1 - c0)
    dr = abs(r1 - r0)
    sc = 1 if c0 < c1 else -1
    sr = 1 if r0 < r1 else -1
    err = dc - dr

    r, c = r0, c0
    while True:
        if (r, c) != (r0, c0) and (r, c) != (r1, c1):
            if 0 <= r < ROWS and 0 <= c < COLS and room[r][c] == "#":
                return False
        if r == r1 and c == c1:
            break
        e2 = 2 * err
        if e2 > -dr:
            err -= dr
            c += sc
        if e2 < dc:
            err += dc
            r += sr
    return True


class Sword(arcade.Sprite):
    def __init__(self, damage: int, cooldown: float):
        super().__init__(scale=0.52)
        self.timer = 0.0
        self.damage = damage
        self.cooldown = cooldown
        self.slash_timer = 0.0
        self.slash_duration = 0.15

        sword_path = DUNGEON_ASSETS / "3" / "Separated Files" / "fc1456.png"
        if sword_path.exists():
            self.tex_right = arcade.Texture(trim_transparent(Image.open(sword_path)))
        else:
            self.tex_right = arcade.Texture(Image.new("RGBA", (22, 6), (220, 230, 245, 255)))
        self.tex_left = self.tex_right.flip_horizontally()
        self.texture = self.tex_right

    def update_sword(self, dt, x, y, look_left, keys, attack_requested, mob_list, room):
        self.timer += dt
        if self.slash_timer > 0:
            self.slash_timer = max(0.0, self.slash_timer - dt)

        wants_attack = attack_requested or (arcade.key.SPACE in keys)
        if wants_attack and self.timer >= self.cooldown:
            self.timer = 0.0
            self.slash_timer = self.slash_duration
            reach = 110
            for mob in list(mob_list):
                dx = mob.center_x - x
                dy = mob.center_y - y
                dist = (dx * dx + dy * dy) ** 0.5
                facing_ok = (dx <= 22 if look_left else dx >= -22) or dist < 58
                if dist <= reach and facing_ok and has_line_of_sight(room, x, y, mob.center_x, mob.center_y):
                    mob.health -= self.damage
                    mob.hit_flash = 0.16

        progress = 1.0 - (self.slash_timer / self.slash_duration) if self.slash_timer > 0 else 0.5
        swing_angle = (-45 + 90 * progress) if self.slash_timer > 0 else 0.0

        if look_left:
            self.texture = self.tex_left
            self.center_x = x - 19
            self.center_y = y - 2
            self.angle = swing_angle if self.slash_timer > 0 else 14.0
        else:
            self.texture = self.tex_right
            self.center_x = x + 19
            self.center_y = y - 2
            self.angle = -swing_angle if self.slash_timer > 0 else -14.0

    def draw_slash(self):
        if self.slash_timer <= 0:
            return
        alpha = int(90 * (self.slash_timer / self.slash_duration))
        arcade.draw_circle_outline(self.center_x, self.center_y, 22, (220, 240, 255, alpha), border_width=2)
