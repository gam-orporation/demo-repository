from pathlib import Path
import arcade
from PIL import Image, ImageDraw, ImageEnhance
from config import COLS, PACK1_PNG, ROWS, TILE


def load_tex(path: Path) -> arcade.Texture:
    if not path.exists():
        raise FileNotFoundError(str(path))
    return arcade.load_texture(str(path))


def trim_transparent(img: Image.Image) -> Image.Image:
    rgba = img.convert("RGBA")
    bbox = rgba.getbbox()
    return rgba.crop(bbox) if bbox else rgba


def enhance_rgba(img: Image.Image, sat: float, bright: float) -> Image.Image:
    rgba = img.convert("RGBA")
    rgb = ImageEnhance.Color(rgba.convert("RGB")).enhance(sat)
    rgb = ImageEnhance.Brightness(rgb).enhance(bright)
    out = rgb.convert("RGBA")
    out.putalpha(rgba.getchannel("A"))
    return out


def _safe_crop(sheet: Image.Image, box):
    w, h = sheet.size
    x0, y0, x1, y1 = box
    x0 = max(0, min(w - 1, x0))
    y0 = max(0, min(h - 1, y0))
    x1 = max(x0 + 1, min(w, x1))
    y1 = max(y0 + 1, min(h, y1))
    crop = sheet.crop((x0, y0, x1, y1)).convert("RGBA")
    if min(crop.getchannel("A").getdata()) < 245:
        return None
    return crop


def load_dungeon_tiles(size: int = TILE):
    sheet_path = PACK1_PNG / "walls_floor.png"
    cracks_floor_path = PACK1_PNG / "decorative_cracks_floor.png"
    cracks_walls_path = PACK1_PNG / "decorative_cracks_walls.png"

    floors = []
    walls = []

    if sheet_path.exists():
        sheet = Image.open(sheet_path).convert("RGBA")

        floor_boxes = [
            (8, 152, 42, 186),
            (114, 158, 146, 190),
            (148, 158, 178, 188),
        ]
        raw_floors = [c for b in floor_boxes if (c := _safe_crop(sheet, b)) is not None]

        crack_patches = []
        if cracks_floor_path.exists():
            c_sheet = Image.open(cracks_floor_path).convert("RGBA")
            for x in range(0, c_sheet.width - 15, 16):
                for y in range(0, c_sheet.height - 15, 16):
                    patch = c_sheet.crop((x, y, x + 16, y + 16))
                    if patch.getbbox():
                        crack_patches.append(patch.resize((size, size), Image.NEAREST))

        for idx, base in enumerate(raw_floors):
            tile = enhance_rgba(base.resize((size, size), Image.NEAREST), 1.05, 0.86)
            floors.append(arcade.Texture(tile))
            if crack_patches:
                overlay = crack_patches[idx % len(crack_patches)].copy()
                alpha = overlay.getchannel("A").point(lambda v: int(v * 0.45))
                overlay.putalpha(alpha)
                floors.append(arcade.Texture(Image.alpha_composite(tile, overlay)))

        wall_boxes = [
            (12, 24, 44, 56),
            (12, 232, 44, 264),
            (8, 36, 44, 72),
        ]
        raw_walls = [c for b in wall_boxes if (c := _safe_crop(sheet, b)) is not None]

        wall_crack_patches = []
        if cracks_walls_path.exists():
            cw_sheet = Image.open(cracks_walls_path).convert("RGBA")
            for x in range(0, cw_sheet.width - 15, 16):
                for y in range(0, cw_sheet.height - 15, 16):
                    patch = cw_sheet.crop((x, y, x + 16, y + 16))
                    if patch.getbbox():
                        wall_crack_patches.append(patch.resize((size, size), Image.NEAREST))

        for idx, base in enumerate(raw_walls):
            tile = enhance_rgba(base.resize((size, size), Image.NEAREST), 0.92, 0.58)
            draw = ImageDraw.Draw(tile)
            draw.rectangle([0, 0, size - 1, 2], fill=(92, 86, 114, 170))
            draw.rectangle([0, size - 6, size - 1, size - 1], fill=(10, 9, 14, 210))
            walls.append(arcade.Texture(tile))
            if wall_crack_patches:
                overlay = wall_crack_patches[idx % len(wall_crack_patches)].copy()
                alpha = overlay.getchannel("A").point(lambda v: int(v * 0.5))
                overlay.putalpha(alpha)
                walls.append(arcade.Texture(Image.alpha_composite(tile, overlay)))

    if not floors:
        floors = [arcade.Texture(Image.new("RGBA", (size, size), (76, 82, 98, 255)))]
    if not walls:
        walls = [arcade.Texture(Image.new("RGBA", (size, size), (34, 31, 45, 255)))]

    return floors, walls


def tile_hash(r: int, c: int, seed: int = 1337) -> int:
    n = r * 374761393 + c * 668265263 + seed * 1442695041
    n = (n ^ (n >> 13)) * 1274126177
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def is_clear_area(room, r: int, c: int, radius: int = 1) -> bool:
    for dr in range(-radius, radius + 1):
        for dc in range(-radius, radius + 1):
            nr, nc = r + dr, c + dc
            if not (0 <= nr < ROWS and 0 <= nc < COLS) or room[nr][nc] == "#":
                return False
    return True


def tile_to_world(r: int, c: int):
    return c * TILE + TILE // 2, (ROWS - 1 - r) * TILE + TILE // 2


def make_bar_texture(ratio: float, fill_color) -> arcade.Texture:
    ratio = max(0.0, min(1.0, ratio))
    img = Image.new("RGBA", (150, 17), (0, 0, 0, 255))
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, 149, 16), outline=(90, 90, 100, 255))
    if ratio > 0:
        draw.rectangle((3, 3, 3 + 144 * ratio, 13), fill=fill_color)
    return arcade.Texture(img)
