from src.game.levels.modern_level import ModernLevel
from src.game.entities.enemy import Enemy
import arcade

class BossLevel(ModernLevel):
    def __init__(self):
        super().__init__()
        self.level_width = 3000
        self.level_height = 1000
        self.boss = None
        self.boss_defeated = False
        from src.game.levels.level2 import Level2
        self.next_level_class = Level2

    def setup(self):
        super().setup()
        self._setup_background("background2")

    def _build_level(self):
        self._create_ground(0, self.level_width)

        self._create_platform(400, 200, 3)
        self._add_coins(450, 280, 3)

        self._create_platform(700, 300, 2)
        self._add_enemy(730, 380)

        self._add_checkpoint(850, 400)

        self._create_platform(1000, 250, 4)
        self._add_shop(1100, 330)

        self._add_water(1350, 0, 200)

        self._create_platform(1600, 200, 8)

        self.boss = Enemy(1850, 280, enemy_type="chaser")
        boss_texture = self.resource_manager.boss_sprites.get("boss")
        if boss_texture:
            self.boss.texture = boss_texture
        self.boss.scale = 3.0
        self.boss.health = 3
        self.boss.damage = 1
        self.boss.speed = 2
        self.enemy_list.append(self.boss)

        self._create_platform(2200, 300, 2)
        self._add_checkpoint(2250, 400)

        self._create_platform(2500, 250, 4)

        self._add_decoration(500, 150, "tree_0", 0.9)
        self._add_decoration(950, 150, "stone_4", 0.8)
        self._add_decoration(1200, 150, "tree_1", 0.7)
        self._add_decoration(2350, 150, "tree_3", 1.0)

    def on_update(self, delta_time):
        super().on_update(delta_time)

        if self.boss and not self.boss_defeated:
            if self.boss not in self.enemy_list:
                self.boss_defeated = True
                self._add_portal(2650, 350)

    def on_draw(self):
        super().on_draw()

        if not self.boss_defeated and self.boss:
            self.camera_system.use_gui_camera()

            arcade.draw_text(
                "BOSS FIGHT!",
                self.window.width / 2, self.window.height - 80,
                arcade.color.RED, 30, anchor_x="center", bold=True
            )

            boss_health_percent = max(0, self.boss.health / 5.0)
            bar_width = 300
            bar_height = 20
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
                arcade.color.RED
            )

            arcade.draw_rectangle_outline(
                self.window.width / 2, bar_y,
                bar_width, bar_height,
                arcade.color.WHITE, 2
            )
