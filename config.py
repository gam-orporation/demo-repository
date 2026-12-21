from pathlib import Path

TILE = 48
COLS = 24
ROWS = 15
WIDTH = COLS * TILE
HEIGHT = ROWS * TILE
TITLE = "Dungeon"

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
TEXTURES_DIR = ASSETS_DIR / "textures"
SLICED_DIR = TEXTURES_DIR / "sliced"
SHEET_PATH = TEXTURES_DIR / "dungeon_sheet.png"
DUNGEON_ASSETS = ASSETS_DIR / "данжион асеты"
PACK1_PNG = DUNGEON_ASSETS / "1" / "PNG"

FLOOR_SATURATION = 1.22
FLOOR_BRIGHTNESS = 1.10
WALL_SATURATION = 1.18
WALL_BRIGHTNESS = 1.06

FULLSCREEN = True
CAMERA_DEADZONE_W = 240
CAMERA_DEADZONE_H = 150
CAMERA_SMOOTH_SPEED = 7.5
CAMERA_ZOOM = 1.0

ENEMY_ARCHETYPES = {
    "skeleton1": {
        "label": "Skeleton",
        "folder": "skeleton1",
        "prefix": "skeleton_v1_",
        "fallback_folder": "skeleton1",
        "fallback_prefix": "skeleton_v1_",
        "hp": 145,
        "damage": 9,
        "speed": 48,
        "attack_cooldown": 1.85,
        "scale": 2.05,
        "ai": "tank",
        "tint": (225, 225, 235),
        "lifesteal": 0.0,
    },
    "skeleton2": {
        "label": "Armored Skeleton",
        "folder": "skeleton2",
        "prefix": "skeleton2_v1_",
        "fallback_folder": "skeleton1",
        "fallback_prefix": "skeleton_v1_",
        "hp": 175,
        "damage": 12,
        "speed": 42,
        "attack_cooldown": 2.0,
        "scale": 2.15,
        "ai": "tank",
        "tint": (210, 215, 235),
        "lifesteal": 0.0,
    },
    "skull": {
        "label": "Skull",
        "folder": "skull",
        "prefix": "skull_v1_",
        "fallback_folder": "skeleton1",
        "fallback_prefix": "skeleton_v1_",
        "hp": 42,
        "damage": 7,
        "speed": 118,
        "attack_cooldown": 1.25,
        "scale": 1.75,
        "ai": "swarm",
        "tint": (205, 235, 255),
        "lifesteal": 0.0,
    },
    "zombie": {
        "label": "Zombie",
        "folder": "zombie",
        "prefix": "zombie_v1_",
        "fallback_folder": "skeleton2",
        "fallback_prefix": "skeleton2_v1_",
        "hp": 210,
        "damage": 15,
        "speed": 34,
        "attack_cooldown": 2.2,
        "scale": 2.2,
        "ai": "brute",
        "tint": (150, 205, 155),
        "lifesteal": 0.0,
    },
    "vampire": {
        "label": "Vampire",
        "folder": "vampire",
        "prefix": "vampire_v1_",
        "fallback_folder": "skeleton1",
        "fallback_prefix": "skeleton_v1_",
        "hp": 105,
        "damage": 11,
        "speed": 84,
        "attack_cooldown": 1.55,
        "scale": 2.05,
        "ai": "vampire",
        "tint": (255, 195, 210),
        "lifesteal": 0.35,
    },
}
