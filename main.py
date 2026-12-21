import random
import arcade
from PIL import Image, ImageDraw
from pyglet.graphics import Batch
from combat import Sword
from config import ASSETS_DIR, COLS, DUNGEON_ASSETS, FULLSCREEN, HEIGHT, ROWS, TILE, TITLE, WIDTH
from entities import Chest, Enemy, Player, Torch, find_safe_tile
from rooms import rrandomroom
from spells import SPELLS_INFO, SpellProjectile, load_spell_frames, load_spell_icons
from tiles import load_dungeon_tiles, load_tex, make_bar_texture, tile_hash, tile_to_world


class GameWindow(arcade.Window):
    def __init__(self):
        super().__init__(WIDTH, HEIGHT, TITLE, fullscreen=FULLSCREEN)
        arcade.set_background_color((18, 17, 22))
        self.keys = set()
        self.mouse_attack = False
        self.batch = Batch()
        self.gameover_batch = Batch()
        self.game_over = False
        self.kills = 0
        self.floor_num = 1
        self.room_warning_timer = 0.0

        self.floor_variants, self.wall_variants = load_dungeon_tiles(TILE)

        skull_path = DUNGEON_ASSETS / "2" / "Character_animation" / "monsters_idle" / "skull" / "v1" / "skull_v1_1.png"
        self.skull_tex = arcade.load_texture(str(skull_path)) if skull_path.exists() else None
        self.gameover_sprites = arcade.SpriteList()
        if self.skull_tex is not None:
            skull_spr = arcade.Sprite(self.skull_tex, scale=6.0)
            self.gameover_sprites.append(skull_spr)

        self.walls = arcade.SpriteList(use_spatial_hash=True)
        self.floors = arcade.SpriteList()
        self.torches = arcade.SpriteList()
        self.players = arcade.SpriteList()
        self.enemies = arcade.SpriteList()
        self.chests = arcade.SpriteList()
        self.hp_line = arcade.SpriteList()
        self.mana_line = arcade.SpriteList()
        self.weapons = arcade.SpriteList()
        self.slots = arcade.SpriteList()
        self.attributes = arcade.SpriteList()
        self.spells = arcade.SpriteList()
        self.spell_icons_list = arcade.SpriteList()
        self.spell_icons = load_spell_icons()
        self.spell_frames = load_spell_frames()
        self.selected_spell = "fireball"
        self.spell_cooldown = 0.0

        self.sword = Sword(35, 0.35)
        self.weapons.append(self.sword)

        self.rooms_count = random.randint(5, 9)
        self.rooms_counter = 1
        self.current_room_type = 1
        self.current_room = rrandomroom(1)

        sr, sc = find_safe_tile(self.current_room, ROWS // 2, COLS // 2)
        self.player = Player(*tile_to_world(sr, sc), 100, 100, 100, 100)
        self.players.append(self.player)

        self._init_hud()
        self._center_gameover(self.width, self.height)
        self.physics = arcade.PhysicsEngineSimple(self.player, self.walls)

    def _center_gameover(self, width, height):
        cx = (width or WIDTH) / 2
        cy = (height or HEIGHT) / 2
        if self.gameover_sprites:
            self.gameover_sprites[0].center_x = cx
            self.gameover_sprites[0].center_y = cy + 55
        self.fonts_gameover.x = cx - 210
        self.fonts_gameover.y = cy - 65

    def on_resize(self, width, height):
        super().on_resize(width, height)
        self._center_gameover(width, height)

    def _init_hud(self):
        self.hp_line.append(arcade.Sprite(make_bar_texture(1.0, (255, 0, 0))))
        self.hp_line[0].center_x, self.hp_line[0].center_y = 96, HEIGHT - 22

        self.mana_line.append(arcade.Sprite(make_bar_texture(1.0, (50, 50, 210))))
        self.mana_line[0].center_x, self.mana_line[0].center_y = 96, HEIGHT - 47

        self.fonts_hp = arcade.Text("", 30, HEIGHT - 28, arcade.color.WHITE, 10, bold=True, batch=self.batch)
        self.fonts_mana = arcade.Text("", 30, HEIGHT - 53, arcade.color.WHITE, 10, bold=True, batch=self.batch)
        self.fonts_room = arcade.Text("", WIDTH - 330, HEIGHT - 28, arcade.color.WHITE, 11, bold=True, batch=self.batch)
        self.fonts_status = arcade.Text("", WIDTH // 2 - 150, HEIGHT - 82, arcade.color.GOLD, 12, bold=True, batch=self.batch)
        self.fonts_gameover = arcade.Text(
            "", (self.width or WIDTH) / 2 - 210, (self.height or HEIGHT) / 2 - 65, arcade.color.WHITE, 20, bold=True, batch=self.gameover_batch
        )

        for i, fname in enumerate([
            "Strength_attribute_symbol.webp",
            "Agility_attribute_symbol.webp",
            "Intelligence_attribute_symbol.webp",
        ]):
            spr = arcade.Sprite(load_tex(ASSETS_DIR / "images" / fname), scale=0.45)
            spr.center_x = 196
            spr.center_y = HEIGHT - 18 - i * 22
            self.attributes.append(spr)

        self.fonts_str = arcade.Text("1", 212, HEIGHT - 24, arcade.color.WHITE, 10, bold=True, batch=self.batch)
        self.fonts_agi = arcade.Text("1", 212, HEIGHT - 46, arcade.color.WHITE, 10, bold=True, batch=self.batch)
        self.fonts_int = arcade.Text("1", 212, HEIGHT - 68, arcade.color.WHITE, 10, bold=True, batch=self.batch)

        for i in range(6):
            img = Image.new("RGBA", (48, 48), (30, 30, 30, 210))
            ImageDraw.Draw(img).rectangle((0, 0, 47, 47), outline=(90, 90, 100, 255))
            slot = arcade.Sprite(arcade.Texture(img))
            slot.center_x = WIDTH // 2 - 120 + i * 50
            slot.center_y = 32
            self.slots.append(slot)

        for name, info in SPELLS_INFO.items():
            idx = info["slot_index"]
            icon_spr = arcade.Sprite(self.spell_icons[name])
            icon_spr.center_x = self.slots[idx].center_x
            icon_spr.center_y = self.slots[idx].center_y
            self.spell_icons_list.append(icon_spr)

    def _spawn_combat_pack(self):
        pool = ["skeleton1", "skeleton2", "zombie", "skull", "vampire"]
        weights = [26, 18, 16, 24, 16]
        for kind in random.choices(pool, weights=weights, k=random.randint(4, 6)):
            self.enemies.append(Enemy(self.walls, self.current_room, kind=kind, floor_scale=self.floor_num))

    def setup(self, entry_side=None):
        self.walls = arcade.SpriteList(use_spatial_hash=True)
        self.floors = arcade.SpriteList()
        self.torches = arcade.SpriteList()
        self.enemies = arcade.SpriteList()
        self.chests = arcade.SpriteList()

        for r in range(ROWS):
            for c in range(COLS):
                cell = self.current_room[r][c]
                cx, cy = tile_to_world(r, c)
                if cell == "#":
                    spr = arcade.Sprite(self.wall_variants[tile_hash(r, c, 11) % len(self.wall_variants)])
                    spr.center_x, spr.center_y = cx, cy
                    self.walls.append(spr)
                else:
                    spr = arcade.Sprite(self.floor_variants[tile_hash(r, c, 3) % len(self.floor_variants)])
                    spr.center_x, spr.center_y = cx, cy
                    self.floors.append(spr)

        for tr, tc in ((1, 3), (1, COLS - 4), (ROWS - 2, 3), (ROWS - 2, COLS - 4)):
            self.torches.append(Torch(*tile_to_world(tr, tc)))

        entry_map = {
            "left": (ROWS // 2, 2),
            "right": (ROWS // 2, COLS - 3),
            "bottom": (ROWS - 3, COLS // 2),
            "top": (2, COLS // 2),
        }
        sr, sc = find_safe_tile(self.current_room, *entry_map.get(entry_side, (ROWS // 2, COLS // 2)))
        self.player.center_x, self.player.center_y = tile_to_world(sr, sc)

        if self.current_room_type == 1:
            self._spawn_combat_pack()
        elif self.current_room_type == 2:
            cr, cc = find_safe_tile(self.current_room, ROWS // 2, COLS // 2)
            self.chests.append(Chest(*tile_to_world(cr, cc)))
        elif self.current_room_type == 3:
            self.enemies.append(Enemy(self.walls, self.current_room, kind="vampire", is_boss=True, floor_scale=self.floor_num))
            self.enemies.append(Enemy(self.walls, self.current_room, kind="skull", floor_scale=self.floor_num))
            self.enemies.append(Enemy(self.walls, self.current_room, kind="skull", floor_scale=self.floor_num))

        self.physics = arcade.PhysicsEngineSimple(self.player, self.walls)

    def cast_spell(self, target_x, target_y):
        info = SPELLS_INFO[self.selected_spell]
        if self.spell_cooldown > 0 or self.player.mana < info["mana"]:
            return
        self.player.mana -= info["mana"]
        self.spell_cooldown = info["cooldown"]
        dx = target_x - self.player.center_x
        dy = target_y - self.player.center_y
        self.player.look_left = dx < 0
        proj = SpellProjectile(
            self.selected_spell,
            self.player.center_x,
            self.player.center_y,
            dx,
            dy,
            self.spell_frames[self.selected_spell],
        )
        self.spells.append(proj)

    def on_key_press(self, key, modifiers):
        self.keys.add(key)
        if key == arcade.key.ESCAPE:
            self.close()
            return
        if key == arcade.key.F11:
            self.set_fullscreen(not self.fullscreen)
            self._center_gameover(self.width, self.height)
            return
        if key == arcade.key.R and self.game_over:
            self.reset_game()
            return
        if key == arcade.key.KEY_1:
            self.selected_spell = "fireball"
        elif key == arcade.key.KEY_2:
            self.selected_spell = "lightning"
        elif key == arcade.key.KEY_3:
            self.selected_spell = "ice_spike"
        if key == arcade.key.E:
            for chest in self.chests:
                if not chest.opened and arcade.get_distance_between_sprites(self.player, chest) < 90:
                    chest.opened = True
                    self.player.health = min(self.player.max_health, self.player.health + 25)
                    self.player.strength += 1

    def on_key_release(self, key, modifiers):
        self.keys.discard(key)

    def on_mouse_press(self, x, y, button, modifiers):
        if self.game_over:
            return
        if button == arcade.MOUSE_BUTTON_LEFT:
            self.mouse_attack = True
            if x < self.player.center_x - 10:
                self.player.look_left = True
            elif x > self.player.center_x + 10:
                self.player.look_left = False
        elif button == arcade.MOUSE_BUTTON_RIGHT:
            self.cast_spell(x, y)

    def on_mouse_release(self, x, y, button, modifiers):
        if button == arcade.MOUSE_BUTTON_LEFT:
            self.mouse_attack = False

    def reset_game(self):
        self.keys.clear()
        self.mouse_attack = False
        self.game_over = False
        self.kills = 0
        self.floor_num = 1
        self.room_warning_timer = 0.0
        self.spells.clear()
        self.spell_cooldown = 0.0
        self.fonts_gameover.text = ""
        self.rooms_count = random.randint(5, 9)
        self.rooms_counter = 1
        self.current_room_type = 1
        self.current_room = rrandomroom(1)
        self.players.clear()
        sr, sc = find_safe_tile(self.current_room, ROWS // 2, COLS // 2)
        self.player = Player(*tile_to_world(sr, sc), 100, 100, 100, 100)
        self.players.append(self.player)
        self.setup()

    def on_update(self, delta_time):
        if self.player.health <= 0:
            self.game_over = True
            self.fonts_gameover.text = f"GAME OVER  |  Kills: {self.kills}  |  Press R"
            return

        if self.room_warning_timer > 0:
            self.room_warning_timer = max(0.0, self.room_warning_timer - delta_time)
            self.fonts_status.text = "Kill all enemies to leave!"
        else:
            self.fonts_status.text = ""

        if self.spell_cooldown > 0:
            self.spell_cooldown = max(0.0, self.spell_cooldown - delta_time)
        else:
            self.player.mana = min(self.player.max_mana, self.player.mana + 6 * delta_time)

        for spell in list(self.spells):
            if spell.update_spell(delta_time, self.enemies, self.current_room):
                spell.remove_from_sprite_lists()

        for enemy in list(self.enemies):
            if enemy.health <= 0:
                enemy.remove_from_sprite_lists()
                self.kills += 1

        self.player.move(delta_time, self.keys)
        self.physics.update()

        self.sword.update_sword(
            delta_time,
            self.player.center_x,
            self.player.center_y,
            self.player.look_left,
            self.keys,
            self.mouse_attack,
            self.enemies,
            self.current_room,
        )
        for enemy in self.enemies:
            enemy.update_enemy(delta_time, self.player.center_x, self.player.center_y, self.players)
        for chest in self.chests:
            chest.update_chest(delta_time)
        for torch in self.torches:
            torch.update_torch(delta_time)

        self.fonts_hp.text = f"HP {int(self.player.health)}/{int(self.player.max_health)}"
        self.fonts_mana.text = f"MP {int(self.player.mana)}/{int(self.player.max_mana)}"
        room_label = {1: "Combat", 2: "Treasure", 3: "BOSS"}[self.current_room_type]
        self.fonts_room.text = f"F{self.floor_num} | Room {self.rooms_counter}/{self.rooms_count} ({room_label}) | Kills: {self.kills}"

        self.hp_line.clear()
        hp_spr = arcade.Sprite(make_bar_texture(self.player.health / max(1, self.player.max_health), (255, 0, 0)))
        hp_spr.center_x, hp_spr.center_y = 96, HEIGHT - 22
        self.hp_line.append(hp_spr)

        self.mana_line.clear()
        mana_spr = arcade.Sprite(make_bar_texture(self.player.mana / max(1, self.player.max_mana), (50, 50, 210)))
        mana_spr.center_x, mana_spr.center_y = 96, HEIGHT - 47
        self.mana_line.append(mana_spr)

        self.fonts_str.text = str(self.player.strength)
        self.fonts_agi.text = str(self.player.agility)
        self.fonts_int.text = str(self.player.intelligence)

        if self.player.center_x < 0 or self.player.center_x > WIDTH or self.player.center_y < 0 or self.player.center_y > HEIGHT:
            if len(self.enemies) > 0:
                sr, sc = find_safe_tile(self.current_room, ROWS // 2, COLS // 2)
                self.player.center_x, self.player.center_y = tile_to_world(sr, sc)
                self.room_warning_timer = 1.5
                return

            if self.player.center_x < 0:
                entry_side = "right"
            elif self.player.center_x > WIDTH:
                entry_side = "left"
            elif self.player.center_y < 0:
                entry_side = "top"
            else:
                entry_side = "bottom"

            if self.rooms_counter >= self.rooms_count:
                self.floor_num = min(25, self.floor_num + 1)
                self.rooms_count = random.randint(5, 9)
                self.rooms_counter = 1
                self.current_room_type = 1
            else:
                self.rooms_counter += 1
                self.current_room_type = (
                    3
                    if self.rooms_counter == self.rooms_count
                    else random.choice([1, 1, 1, 1, 1, 1, 1, 1, 2])
                )

            self.current_room = rrandomroom(self.current_room_type)
            self.setup(entry_side=entry_side)

    def on_draw(self):
        self.clear()

        self.floors.draw()
        self.walls.draw()
        self.torches.draw()
        self.chests.draw()
        self.enemies.draw()
        self.players.draw()
        self.weapons.draw()
        self.sword.draw_slash()
        self.spells.draw()

        self.hp_line.draw()
        self.mana_line.draw()
        self.attributes.draw()
        self.slots.draw()
        self.spell_icons_list.draw()
        self.batch.draw()

        if self.game_over:
            arcade.draw_lrbt_rectangle_filled(0, self.width or WIDTH, 0, self.height or HEIGHT, (10, 8, 12, 210))
            self.gameover_sprites.draw()
            self.gameover_batch.draw()


def main():
    window = GameWindow()
    window.setup()
    arcade.run()


if __name__ == "__main__":
    main()
