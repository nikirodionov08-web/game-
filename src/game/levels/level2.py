from src.game.levels.modern_level import ModernLevel
from src.game.entities.enemy import Enemy
import arcade

class Level2(ModernLevel):

    def __init__(self):
        super().__init__()
        self.level_width = 4000
        self.level_height = 1200
        self.boss = None
        self.boss_defeated = False
        self.next_level_class = None

    def setup(self):
        super().setup()
        self._setup_background("background3")

    def _build_level(self):
        self._create_ground(0, self.level_width)

        self._create_platform(300, 180, 3)
        self._add_coins(350, 260, 3)

        self._create_platform(600, 250, 3)
        self._add_enemy(650, 330)
        self._create_platform(850, 200, 2)
        self._add_enemy(880, 280)

        self._add_checkpoint(1000, 400)

        self._create_platform(1150, 300, 2)
        self._create_platform(1300, 400, 2)
        self._create_platform(1450, 350, 3)
        self._add_coins(1500, 430, 2)
        self._add_enemy(1480, 430)

        self._create_platform(1650, 250, 4)
        self._add_shop(1750, 330)

        self._add_water(1900, 0, 250)

        self._create_platform(2200, 200, 2)
        self._create_platform(2350, 300, 2)
        self._create_platform(2500, 250, 3)
        self._add_enemy(2530, 330)

        self._add_checkpoint(2700, 400)

        self._create_platform(2900, 220, 5)
        self._add_enemy(2950, 300)
        self._add_enemy(3050, 300)

        self._create_platform(3250, 250, 8)

        self.boss = Enemy(3450, 330, enemy_type="chaser")
        boss_texture = self.resource_manager.boss_sprites.get("boss")
        if boss_texture:
            self.boss.texture = boss_texture
        self.boss.scale = 3.5
        self.boss.health = 5
        self.boss.damage = 1
        self.boss.speed = 2.5
        self.enemy_list.append(self.boss)

        self._create_platform(3700, 300, 3)

        self._add_decoration(450, 150, "tree_0", 1.0)
        self._add_decoration(800, 150, "stone_4", 0.9)
        self._add_decoration(1300, 150, "tree_1", 0.8)
        self._add_decoration(1800, 150, "stone_4", 0.7)
        self._add_decoration(2400, 150, "tree_3", 1.1)
        self._add_decoration(3100, 150, "stone_4", 0.8)
        self._add_decoration(3650, 150, "tree_0", 1.0)

    def on_update(self, delta_time):
        super().on_update(delta_time)

        if self.boss and not self.boss_defeated:
            if self.boss not in self.enemy_list:
                self.boss_defeated = True
                self._add_portal(3750, 380)

    def on_draw(self):
        super().on_draw()

        if not self.boss_defeated and self.boss:
            self.camera_system.use_gui_camera()

            arcade.draw_text(
                "BOSS BATTLE - LEVEL 2",
                self.window.width / 2, self.window.height - 80,
                arcade.color.RED, 30, anchor_x="center", bold=True
            )

            boss_health_percent = max(0, self.boss.health / 5.0)
            bar_width = 350
            bar_height = 25
            bar_x = self.window.width / 2 - bar_width / 2
            bar_y = self.window.height - 120

            arcade.draw_rectangle_filled(
                self.window.width / 2, bar_y,
                bar_width, bar_height,
                arcade.color.DARK_RED
            )

            arcade.draw_rectangle_filled(
                bar_x + (bar_width * boss_health_percent) / 2, bar_y,
                bar_width * boss_health_percent, bar_height,
                arcade.color.ORANGE_RED
            )

            arcade.draw_rectangle_outline(
                self.window.width / 2, bar_y,
                bar_width, bar_height,
                arcade.color.WHITE, 3
            )

            arcade.draw_text(
                f"Boss HP: {self.boss.health}/5",
                self.window.width / 2, bar_y - 5,
                arcade.color.WHITE, 16, anchor_x="center", bold=True
            )
