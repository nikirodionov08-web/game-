import arcade
import random
from src.game.levels.base_level import BaseLevel
from src.game.entities.enemy import Enemy

class Level1(BaseLevel):

    def __init__(self):
        super().__init__()
        self.level_width = 6000
        self.level_height = 1500

    def _build_day_geometry(self):
        ground_texture = arcade.load_texture(":resources:/images/tiles/grassMid.png")
        dirt_texture = arcade.load_texture(":resources:/images/tiles/grassCenter.png")
        platform_texture = arcade.load_texture(":resources:/images/tiles/boxCrate_double.png")

        tile_size = 64
        for x in range(0, self.level_width, tile_size):
            wall = arcade.Sprite()
            wall.texture = ground_texture
            wall.center_x = x
            wall.center_y = tile_size / 2
            wall.width = tile_size
            wall.height = tile_size
            self.wall_list.append(wall)

            wall = arcade.Sprite()
            wall.texture = dirt_texture
            wall.center_x = x
            wall.center_y = -tile_size / 2
            wall.width = tile_size
            wall.height = tile_size
            self.wall_list.append(wall)

        platform_positions = [
            (300, 200, 2), (500, 300, 1), (700, 250, 2),
            (1000, 350, 1), (1200, 450, 2), (1400, 400, 1),
            (1600, 500, 2), (1800, 350, 1),
            (2000, 550, 3), (2300, 600, 2), (2600, 650, 1),
            (3000, 300, 4), (3400, 400, 3),
            (3800, 500, 2), (4100, 450, 3), (4400, 550, 2),
            (4700, 600, 2), (5000, 500, 3), (5400, 400, 2),
        ]

        for x, y, width_blocks in platform_positions:
            for i in range(width_blocks):
                platform = arcade.Sprite()
                platform.texture = platform_texture
                platform.center_x = x + (i * tile_size)
                platform.center_y = y
                platform.width = tile_size
                platform.height = tile_size
                self.wall_list.append(platform)

        wall_positions = [
            (1500, 150, 3), (2500, 150, 2), (3500, 150, 3), (4500, 150, 2)
        ]

        for x, y, height_blocks in wall_positions:
            for i in range(height_blocks):
                wall = arcade.Sprite()
                wall.texture = platform_texture
                wall.center_x = x
                wall.center_y = y + (i * tile_size)
                wall.width = tile_size
                wall.height = tile_size
                self.wall_list.append(wall)

        for i in range(5):
            platform = arcade.Sprite()
            platform.texture = arcade.load_texture(":resources:/images/tiles/boxCrate_double.png")
            platform.center_x = self.level_width - 300 + (i * tile_size)
            platform.center_y = 300
            platform.width = tile_size
            platform.height = tile_size
            self.wall_list.append(platform)

        self._spawn_day_enemies()

    def _build_night_geometry(self):
        stone_texture = arcade.load_texture(":resources:/images/tiles/stoneMid.png")
        stone_center = arcade.load_texture(":resources:/images/tiles/stoneCenter.png")
        crate_texture = arcade.load_texture(":resources:/images/tiles/boxCrate_single.png")

        tile_size = 64

        for x in range(0, self.level_width, tile_size):
            wall = arcade.Sprite()
            wall.texture = stone_texture
            wall.center_x = x
            wall.center_y = tile_size / 2
            wall.width = tile_size
            wall.height = tile_size
            self.wall_list_night.append(wall)

            wall = arcade.Sprite()
            wall.texture = stone_center
            wall.center_x = x
            wall.center_y = -tile_size / 2
            wall.width = tile_size
            wall.height = tile_size
            self.wall_list_night.append(wall)

        night_platforms = [
            (400, 180, 2), (700, 220, 1), (950, 180, 2),
            (1200, 380, 1), (1450, 480, 1), (1700, 420, 2),
            (1950, 520, 1), (2200, 460, 2),
            (2500, 580, 2), (2800, 650, 1), (3100, 700, 2),
            (3500, 600, 2), (3800, 500, 2), (4100, 400, 3),
            (4500, 480, 1), (4750, 520, 1), (5000, 560, 2),
            (5300, 480, 2), (5600, 420, 2),
        ]

        for x, y, width_blocks in night_platforms:
            for i in range(width_blocks):
                platform = arcade.Sprite()
                platform.texture = crate_texture
                platform.center_x = x + (i * tile_size)
                platform.center_y = y
                platform.width = tile_size
                platform.height = tile_size
                self.wall_list_night.append(platform)

        night_walls = [
            (800, 150, 4), (1600, 150, 5), (2400, 150, 4),
            (3200, 150, 3), (4000, 150, 4), (4800, 150, 3)
        ]

        for x, y, height_blocks in night_walls:
            for i in range(height_blocks):
                wall = arcade.Sprite()
                wall.texture = crate_texture
                wall.center_x = x
                wall.center_y = y + (i * tile_size)
                wall.width = tile_size
                wall.height = tile_size
                self.wall_list_night.append(wall)

    def _spawn_day_enemies(self):
        patrol_positions = [
            (800, 150), (1500, 150), (2200, 150),
            (3000, 350), (3800, 550), (4500, 150), (5200, 450)
        ]

        for x, y in patrol_positions:
            enemy = Enemy(x, y, enemy_type="patrol")
            self.enemy_list.append(enemy)

        chaser_positions = [
            (1200, 150), (2500, 150), (4000, 150)
        ]

        for x, y in chaser_positions:
            enemy = Enemy(x, y, enemy_type="chaser")
            enemy.speed = 3
            enemy.health = 70
            self.enemy_list.append(enemy)

    def setup(self):
        super().setup()

        if self.time_system.is_day:
            self._spawn_day_enemies()

    def on_update(self, delta_time):
        super().on_update(delta_time)

        if self.player.center_x > self.level_width - 300:
            self._level_complete()

    def on_draw(self):
        super().on_draw()

        if self.player.center_x > self.level_width - 1500:
            self.camera_system.use_game_camera()
            arcade.draw_text(
                "FINISH",
                self.level_width - 300,
                400,
                arcade.color.GOLD,
                font_size=40,
                anchor_x="center",
                bold=True
            )
