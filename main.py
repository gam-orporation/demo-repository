from rooms import rrandomroom
import arcade
import random
from PIL import Image, ImageDraw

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
        self.texture_default = arcade.load_texture("данжион асеты/3/Separated Files/fc1456.png")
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
        self.health = health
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
    
    def update(self, dt, player_x, player_y):
        dx = 0
        dy = 0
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


class Player(arcade.Sprite):
    def __init__(self, x, y, health, max_health):
        super().__init__(scale=0.5)
        self.center_x = x
        self.center_y = y
        self.health = health
        self.max_health = max_health
        self.speed = 200
        self.look_left = False
        self.sword = True

        self.idle_right = arcade.load_texture(
            ":resources:images/animated_characters/male_person/malePerson_idle.png"
        )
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

        self.texture = self.idle_right
        self.frame_num = 0
        self.timer = 0.0

    def move(self, dt, keys):
        dx = 0
        dy = 0

        if arcade.key.LEFT in keys or arcade.key.A in keys:
            dx -= 1
        if arcade.key.RIGHT in keys or arcade.key.D in keys:
            dx += 1
        if arcade.key.UP in keys or arcade.key.W in keys:
            dy += 1
        if arcade.key.DOWN in keys or arcade.key.S in keys:
            dy -= 1

        if dx != 0 and dy != 0:
            dx *= 0.7
            dy *= 0.7

        self.change_x = dx * self.speed * dt
        self.change_y = dy * self.speed * dt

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


class GameWindow(arcade.Window):
    def __init__(self):
        super().__init__(WIDTH, HEIGHT, TITLE)
        arcade.set_background_color((24, 22, 26))
        self.keys = set()
        self.walls = arcade.SpriteList(use_spatial_hash=True)
        self.floors = arcade.SpriteList()
        self.players = arcade.SpriteList()
        self.zombies = arcade.SpriteList()
        self.zombies_counter = 0
        self.weapons = arcade.SpriteList()
        self.hitboxes = arcade.SpriteList()
        self.sword = Sword(99999, 5)
        self.weapons.append(self.sword)
        self.rooms_count = random.randint(4, 10)
        self.rooms_counter = 1
        self.unique_room = random.randint(1, 2)
        self.current_room = ROOM
        self.player = Player(WIDTH // 2, HEIGHT // 2, 100, 100)
        self.players.append(self.player)
    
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
        self.weapons.update(delta_time, self.player.center_x, self.player.center_y, self.player.look_left, self.keys, self.zombies)
        self.zombies.update(delta_time, self.player.center_x, self.player.center_y)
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


def main():
    GameWindow().setup()
    arcade.run()


if __name__ == "__main__":
    main()
