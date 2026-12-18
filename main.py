import arcade
from rooms import rrandomroom
from PIL import Image, ImageDraw
import random
from pyglet.graphics import Batch

WIDTH = 800
HEIGHT = 500
TILE = 50
TITLE = "Стартовая комната"

ROOM = [
    "#######..#######",
    "#..............#",
    "#..............#",
    "#....######....#",
    "................",
    "................",
    "#..............#",
    "#..............#",
    "#..............#",
    "#######..#######",
]


def make_wall_texture(size):
    img = Image.new("RGBA", (size, size), (68, 63, 72, 255))
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, size - 1, 2], fill=(112, 105, 118, 255))
    draw.rectangle([0, size // 2, size - 1, size // 2 + 1], fill=(42, 38, 45, 255))
    draw.rectangle([0, size - 2, size - 1, size - 1], fill=(35, 32, 38, 255))

    mid_x = size // 2
    draw.rectangle([mid_x, 2, mid_x + 1, size // 2], fill=(42, 38, 45, 255))
    draw.rectangle([size // 4, size // 2 + 2, size // 4 + 1, size - 2], fill=(42, 38, 45, 255))
    draw.rectangle([(size * 3) // 4, size // 2 + 2, (size * 3) // 4 + 1, size - 2], fill=(42, 38, 45, 255))

    for y in range(3, size - 2, 4):
        for x in range(2, size - 2, 5):
            if (x + y) % 8 == 0:
                draw.point((x, y), fill=(86, 80, 92, 255))
            elif (x * y) % 7 == 0:
                draw.point((x, y), fill=(52, 48, 56, 255))

    return arcade.Texture(img)


def make_floor_texture(size):
    img = Image.new("RGBA", (size, size), (96, 86, 76, 255))
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, size - 1, size - 1], outline=(66, 59, 52, 255))
    draw.line([1, 1, size - 2, 1], fill=(118, 107, 95, 255))
    draw.line([1, 1, 1, size - 2], fill=(112, 101, 90, 255))

    draw.point((12, 14), fill=(76, 68, 60, 255))
    draw.point((13, 14), fill=(76, 68, 60, 255))
    draw.point((34, 31), fill=(114, 103, 91, 255))
    draw.point((28, 38), fill=(76, 68, 60, 255))

    return arcade.Texture(img)


class Sword(arcade.Sprite):
    def __init__(self, damage, cooldown):
        super().__init__(scale=0.5)
        self.timer = 0
        self.damage = damage
        self.texture_default = arcade.load_texture("assets/данжион асеты/3/Separated Files/fc1456.png")
        self.center_x = 0
        self.center_y = 0
        self.cooldown = cooldown
        self.animation_step = 0
        self.lookleft1 = None 

    def update(self, dt, x, y, lookleft, keys, mob_list):
        self.timer += dt
        if (not arcade.key.W in keys and not arcade.key.UP in keys) and (not arcade.key.S in keys and not arcade.key.DOWN in keys):
            if lookleft is True:
                self.center_x = x - 35
                self.texture = self.texture_default.flip_horizontally()
            else:
                self.center_x = x + 35
                self.texture = self.texture_default
            self.angle = 0
            self.center_y = y - 10
        else:
            if arcade.key.W in keys or arcade.key.UP in keys:
                self.center_x = x
                self.center_y = y + 35
                if lookleft:
                    self.texture = self.texture_default
                    self.angle = (270 + 45)
                else:
                    self.texture = self.texture_default.flip_horizontally()
                    self.angle = -(270 + 45)
            else:
                if arcade.key.S in keys or arcade.key.DOWN in keys:
                    self.center_x = x
                    self.center_y = y - 50
                    if lookleft:
                        self.texture = self.texture_default
                        self.angle = (270 + 45) - 180
                    else:
                        self.texture = self.texture_default.flip_horizontally()
                        self.angle = -(270 + 45) - 180
        if arcade.key.SPACE in keys:
            print(self.timer)
            if self.timer // self.cooldown > 0:
                self.timer = 0
                damage_list = arcade.check_for_collision_with_list(self, mob_list)
                for total in damage_list:
                    total.health -= self.damage


class Zombie_default(arcade.Sprite):
    def __init__(self, health, walls):
        super().__init__(scale=0.5)
        self.damagetimer = 3
        self.health = health
        self.damage = 5
        self.center_x = random.randint(TILE, WIDTH - TILE)
        self.center_y = random.randint(TILE, HEIGHT - TILE)
        self.idle_right = arcade.load_texture(
            ":resources:images/animated_characters/male_person/malePerson_idle.png"
        )
        self.physics = arcade.PhysicsEngineSimple(self, walls)
        self.speed = 100
        self.look_left = False
        self.texture = self.idle_right
        self.frame_num = 0
        self.timer = 0.0

        self.walk_right = []
        for i in range(8):
            tex = arcade.load_texture(
                f":resources:images/animated_characters/male_person/malePerson_walk{i}.png"
            )
            self.walk_right.append(tex)
        
        self.idle_left = self.idle_right.flip_horizontally()
        self.walk_left = []
        for tex in self.walk_right:
            self.walk_left.append(tex.flip_horizontally())
    
    def update(self, dt, player_x, player_y, player_list):
        dx = 0
        dy = 0
        self.damagetimer += dt
        self.physics.update()

        if not player_x == self.center_x:
            if player_x > self.center_x:
                dx += 1
            else:
                dx -= 1
        if not player_y == self.center_y:
            if player_y > self.center_y:
                dy += 1
            else:
                dy -= 1
        
        if dx != 0 and dy != 0:
            dx *= 0.7
            dy *= 0.7

        self.center_x += dx * self.speed * dt
        self.center_y += dy * self.speed * dt

        if dx < 0:
            self.look_left = True
        elif dx > 0:
            self.look_left = False

        is_moving = (dx != 0) or (dy != 0)
        if is_moving:
            self.timer += dt
            if self.timer >= 0.1:
                self.timer = 0.0
                self.frame_num = (self.frame_num + 1) % len(self.walk_right)

            if self.look_left:
                self.texture = self.walk_left[self.frame_num]
            else:
                self.texture = self.walk_right[self.frame_num]
        else:
            self.frame_num = 0
            self.timer = 0.0
            if self.look_left:
                self.texture = self.idle_left
            else:
                self.texture = self.idle_right
        if self.damagetimer // 3 > 0:
            self.damagetimer = 0
            damage_list = arcade.check_for_collision_with_list(self, player_list)
            for total in damage_list:
                    total.health -= self.damage


class Player(arcade.Sprite):
    def __init__(self, x, y, health, max_health, mana, max_mana):
        super().__init__(scale=2.4)
        self.dash_coldown = 0
        self.is_dash_progress = False
        self.dash_progress = 0
        self.slots_have = [None, None, None, None, None, None]
        self.strenght = 0
        self.agility = 0
        self.intilegy = 0
        self.center_x = x
        self.center_y = y
        self.mana = mana
        self.mana_regen = 1 + self.intilegy * 0.2
        self.max_mana = max_mana + self.intilegy * 2
        self.health = health
        self.max_health = max_health + self.strenght * 2
        self.speed = 200 + self.agility * 1
        self.look_left = False
        self.sword = True

        self.idle_right = arcade.load_texture(
            "assets/frames/row_1_frame_1.png"
        )
        self.walk_right = []
        for i in range(1, 9):
            tex = arcade.load_texture(
                f"assets/frames/row_2_frame_{i}.png"
            )
            self.walk_right.append(tex)

        self.idle_left = self.idle_right.flip_horizontally()
        self.walk_left = []
        for tex in self.walk_right:
            self.walk_left.append(tex.flip_horizontally())

        self.dash_right = []
        for i in range(1, 7):
            tex = arcade.load_texture(
                f"assets/frames/row_9_frame_{i}.png"
            )
            self.dash_right.append(tex)

        self.dash_left = []
        for tex in self.dash_right:
            self.dash_left.append(tex.flip_horizontally())

        self.texture = self.idle_right
        self.frame_num = 0
        self.dash_frame_num = 0
        self.timer = 0.0

    def move(self, dt, keys):
        dx = 0
        dy = 0
        
        self.dash_coldown += dt
        if arcade.key.LSHIFT in keys and self.dash_coldown // 2 > 0:
            self.dash_coldown = 0
            self.is_dash_progress = True
        
        else:
            if arcade.key.A in keys and not self.is_dash_progress:
                dx -= 1
            if arcade.key.D in keys and not self.is_dash_progress:
                dx += 1
            if arcade.key.W in keys and not self.is_dash_progress:
                dy += 1
            if arcade.key.S in keys and not self.is_dash_progress:
                dy -= 1

        if dx != 0 and dy != 0:
            dx *= 0.7
            dy *= 0.7

        if dx < 0:
            self.look_left = True
        elif dx > 0:
            self.look_left = False

        if self.is_dash_progress and self.dash_progress // 0.3 <= 0:
            if arcade.key.W in keys and arcade.key.D in keys:
                self.change_y = 2.1 * self.speed * dt
                self.change_x = 2.1 * self.speed * dt
            elif arcade.key.W in keys and arcade.key.A in keys:
                self.change_y = 2.1 * self.speed * dt
                self.change_x = -2.1 * self.speed * dt
            elif arcade.key.W in keys:
                self.change_y = 3 * self.speed * dt

            elif arcade.key.S in keys and arcade.key.D in keys:
                self.change_y = -2.1 * self.speed * dt
                self.change_x = 2.1 * self.speed * dt
            elif arcade.key.S in keys and arcade.key.A in keys:
                self.change_x = -2.1 * self.speed * dt
                self.change_y = -2.1 * self.speed * dt
            elif arcade.key.S in keys:
                self.change_y = -3 * self.speed * dt
            else:
                if self.look_left:
                    self.change_x = -3 * self.speed * dt
                else:
                    self.change_x = 3 * self.speed * dt
            self.dash_progress += dt
        else:
            self.dash_progress = 0
            self.is_dash_progress = False
            self.change_x = dx * self.speed * dt
            self.change_y = dy * self.speed * dt

        is_moving = (dx != 0) or (dy != 0)
        if is_moving:
            self.timer += dt
            if self.timer >= 0.1:
                self.timer = 0.0
                self.frame_num = (self.frame_num + 1) % len(self.walk_right)

            if self.look_left:
                self.texture = self.walk_left[self.frame_num]
            else:
                self.texture = self.walk_right[self.frame_num]
        elif self.is_dash_progress:
            self.timer += dt
            if self.timer >= 0.1:
                self.timer = 0.0
                self.dash_frame_num = (self.dash_frame_num + 1) % len(self.dash_right)

            if self.look_left:
                self.texture = self.dash_left[self.dash_frame_num]
            else:
                self.texture = self.dash_right[self.dash_frame_num]
        else:
            self.frame_num = 0
            self.timer = 0.0
            if self.look_left:
                self.texture = self.idle_left
            else:
                self.texture = self.idle_right


class GameWindow(arcade.Window):
    def __init__(self):
        super().__init__(WIDTH, HEIGHT, TITLE)
        arcade.set_background_color((24, 22, 26))
        self.keys = set()
        self.batch = Batch()
        self.walls = arcade.SpriteList(use_spatial_hash=True)
        self.floors = arcade.SpriteList()
        self.players = arcade.SpriteList()
        self.zombies = arcade.SpriteList()
        self.hp_line = arcade.SpriteList()
        self.mana_line = arcade.SpriteList()
        self.zombies_counter = 0
        self.sword = Sword(99999, 1.2)
        self.slots = arcade.SpriteList()
        self.weapons = arcade.SpriteList()
        self.weapons.append(self.sword)
        self.rooms_count = random.randint(4, 10)
        self.rooms_counter = 1
        self.unique_room = random.randint(1, 2)
        self.current_room = ROOM

        self.player = Player(WIDTH // 2, HEIGHT // 2, 100, 100, 100, 100)
        self.players.append(self.player)

        img = Image.new("RGBA", (150, 17), (230, 0, 0, 255))
        draw1 = ImageDraw.Draw(img)
        draw1.rectangle((0, 0, 149, 16), fill=(0, 0, 0))
        draw1.rectangle((3, 3, 145 * (self.player.mana / self.player.max_mana), 13.5), fill="red")
        hp_l = arcade.Sprite(arcade.Texture(img))
        hp_l.center_x = 90
        hp_l.center_y = 480
        self.hp_line.append(hp_l)
        
        self.fonts_hp = arcade.Text(
            "",
            30,
            474,
            arcade.color.WHITE,
            10, bold=True,
            align="left",
            font_name=("Kenney Pixel", "DejaVu Serif"),
            width=1,
            batch=self.batch,
        )

        img = Image.new("RGBA", (150, 17), (230, 0, 0, 255))
        draw2 = ImageDraw.Draw(img)
        draw2.rectangle((0, 0, 149, 16), fill=(0, 0, 0))
        draw2.rectangle((3, 3, 145 * (self.player.mana / self.player.max_mana), 13.5), fill=(50, 50, 210))
        mana_l = arcade.Sprite(arcade.Texture(img))
        mana_l.center_x = 90
        mana_l.center_y = 455
        self.mana_line.append(mana_l)

        self.fonts_mana = arcade.Text(
            "",
            30,
            449,
            arcade.color.WHITE,
            10, bold=True,
            align="left",
            font_name=("Kenney Pixel", "DejaVu Serif"),
            width=1,
            batch=self.batch,
        )

        self.atributes = arcade.SpriteList()
        textures_of_atribut = ["assets/images/Strength_attribute_symbol.webp", "assets/images/Agility_attribute_symbol.webp", "assets/images/Intelligence_attribute_symbol.webp"]
        for i in range(len(textures_of_atribut)):
            a = arcade.Sprite(textures_of_atribut[i], scale=0.4)
            a.center_x = 190
            a.center_y = 490 - i * 20
            self.atributes.append(a)

        self.fonts_atr_s = arcade.Text(
        "1",
        203,
        483,
        arcade.color.WHITE, 10, bold=True,
        font_name=("Kenney Pixel", "DejaVu Serif"),
        width=1, batch=self.batch)
        self.fonts_atr_a = arcade.Text(
        "1",
        203,
        463,
        arcade.color.WHITE, 10, bold=True,
        font_name=("Kenney Pixel", "DejaVu Serif"),
        width=1, batch=self.batch)
        self.fonts_atr_i = arcade.Text(
        "1",
        203,
        443,
        arcade.color.WHITE, 10, bold=True,
        font_name=("Kenney Pixel", "DejaVu Serif"),
        width=1, batch=self.batch)

        for i in range(6):
            img = Image.new("RGBA", (50, 50), (230, 0, 0, 255))
            draw_slot = ImageDraw.Draw(img)
            draw_slot.rectangle((0, 0, 50, 50), fill=(30, 30, 30, 200))
            draw_slot.rectangle((4, 4, 42, 42), fill=(50, 50, 50, 200))
            slot = arcade.Sprite(arcade.Texture(img))
            slot.center_x = 250 + i * 50
            slot.center_y = 30
            self.slots.append(slot)

        for i in range(5):
            img = Image.new("RGBA", (50, 50), (230, 0, 0, 255))
            draw_slot_a = ImageDraw.Draw(img)
            draw_slot_a.rectangle((0, 0, 50, 50), fill=(30, 30, 30, 200))
            draw_slot_a.rectangle((4, 4, 42, 42), fill=(50, 50, 50, 200))
            slot = arcade.Sprite(arcade.Texture(img))
            slot.center_x = 30
            if i == 0:
                slot.center_y = 185
            else:
                slot.center_y = 200 + i * 50
            self.slots.append(slot)

    def setup(self):
        wall_tex = make_wall_texture(TILE)
        floor_tex = make_floor_texture(TILE)

        rows = len(self.current_room)
        cols = len(self.current_room[0])


        for r in range(rows):
            for c in range(cols):
                cell = self.current_room[rows - 1 - r][c]
                cx = c * TILE + TILE // 2
                cy = r * TILE + TILE // 2

                if cell == "#":
                    wall = arcade.Sprite(wall_tex)
                    wall.center_x = cx
                    wall.center_y = cy
                    self.walls.append(wall)
                else:
                    floor = arcade.Sprite(floor_tex)
                    floor.center_x = cx
                    floor.center_y = cy
                    self.floors.append(floor)
        
        if self.zombies_counter != 0:
            for zombie in range(self.zombies_counter):
                self.zombies.append(Zombie_default(100, self.walls))
        self.physics = arcade.PhysicsEngineSimple(self.player, self.walls)

    def on_key_press(self, key, modifiers):
        self.keys.add(key)

    def on_key_release(self, key, modifiers):
        self.keys.discard(key)

    def on_update(self, delta_time):
        for zombie in self.zombies:
            if zombie.health <= 0:
                self.zombies.remove(zombie)
        self.player.move(delta_time, self.keys)
        self.fonts_hp.text = str(self.player.health)
        self.fonts_mana.text = str(self.player.mana)

        if self.player.health >= 0:
            img = Image.new("RGBA", (150, 17), (230, 0, 0, 255))
            draw1 = ImageDraw.Draw(img)
            draw1.rectangle((0, 0, 149, 16), fill=(0, 0, 0))
            draw1.rectangle((3, 3, 3 + 145 * (self.player.health / self.player.max_health), 13), fill=(255, 0, 0))
            hp_l = arcade.Sprite(arcade.Texture(img))
            hp_l.center_x = 90
            hp_l.center_y = 480
        self.hp_line.clear()
        self.hp_line.append(hp_l)

        if self.player.mana >= 0:
            img = Image.new("RGBA", (150, 17), (230, 0, 0, 255))
            draw2 = ImageDraw.Draw(img)
            draw2.rectangle((0, 0, 149, 16), fill=(0, 0, 0))
            draw2.rectangle((3, 3, 3 + 145 * (self.player.mana / self.player.max_mana), 13), fill=(50, 50, 210))
            mana_l = arcade.Sprite(arcade.Texture(img))
            mana_l.center_x = 90
            mana_l.center_y = 455
        self.mana_line.clear()
        self.mana_line.append(mana_l)

        self.fonts_atr_s.text = self.player.strenght
        self.fonts_atr_a.text = self.player.agility
        self.fonts_atr_i.text = self.player.intilegy
        self.weapons.update(delta_time, self.player.center_x, self.player.center_y, self.player.look_left, self.keys, self.zombies)
        self.zombies.update(delta_time, self.player.center_x, self.player.center_y, self.players)

        if (0 > self.player.center_x or self.player.center_x > WIDTH) or (0 > self.player.center_y or self.player.center_y > HEIGHT):
            if self.rooms_count - 1 == self.rooms_counter:
                type = 3
                self.current_room = rrandomroom(type)
            else:
                type = random.choice([1, 1, 1, 1, 1, 1, 1, 1, 1, 2])
                self.current_room = rrandomroom(random.choice([1, 1, 1, 1, 1, 1, 1, 1, 1, 2]) if self.unique_room == 1 else 1)
            self.walls = arcade.SpriteList(use_spatial_hash=True)
            self.floors = arcade.SpriteList()
            if 0 > self.player.center_x or self.player.center_x > WIDTH:
                if 0 > self.player.center_x:
                    self.player.center_x = self.player.center_x * -1 + WIDTH - 10
                else:
                    self.player.center_x = self.player.center_x - WIDTH + 10
            elif 0 > self.player.center_y or self.player.center_y > HEIGHT:
                if 0 > self.player.center_y:
                    self.player.center_y = self.player.center_y * -1 + HEIGHT - 10
                else:
                    self.player.center_y = self.player.center_y - HEIGHT + 10
            if type == 2 or type == 3:
                self.zombies_counter = 0
            else:
                self.zombies_counter = random.randint(4, 6)
            self.zombies = arcade.SpriteList()
            self.rooms_counter += 1
            self.setup()

        self.physics.update()

    def on_draw(self):
        self.clear()
        self.floors.draw()
        self.walls.draw()
        self.weapons.draw()
        self.zombies.draw()
        self.players.draw()
        self.hp_line.draw()
        self.mana_line.draw()
        self.atributes.draw()
        self.slots.draw()
        self.batch.draw()


def main():
    GameWindow().setup()
    arcade.run()


if __name__ == "__main__":
    main()
