import arcade
from src.game.entities.player import Player
from src.game.entities.bullet import Bullet
from src.game.entities.enemy import Enemy
from src.game.systems.camera import CameraSystem
from src.game.systems.pause import PauseOverlay
from src.game.systems.time_system import TimeSystem
from src import settings

class BaseLevel(arcade.View):

    def __init__(self):
        super().__init__()

        self.player_list = None
        self.wall_list = None
        self.wall_list_night = None
        self.bullet_list = None
        self.enemy_list = None
        self.collectible_list = None

        self.player = None
        self.physics_engine = None

        self.camera_system = None
        self.pause_overlay = None
        self.time_system = TimeSystem()

        self.keys_pressed = set()

        self.shoot_sound = None
        self.jump_sound = None
        self.hit_sound = None

        self.level_width = 6000
        self.level_height = 1500
        self.gravity = 0.8

        self.game_over = False
        self.level_complete = False
        self.enemy_kill_count = 0

    def setup(self):
        self.player_list = arcade.SpriteList()
        self.wall_list = arcade.SpriteList(use_spatial_hash=True)
        self.wall_list_night = arcade.SpriteList(use_spatial_hash=True)
        self.bullet_list = arcade.SpriteList()
        self.enemy_list = arcade.SpriteList()
        self.collectible_list = arcade.SpriteList()

        self.player = Player()
        self.player.center_x = 200
        self.player.center_y = 300
        self.player_list.append(self.player)

        self.camera_system = CameraSystem(
            self.window.width,
            self.window.height,
            self.level_width,
            self.level_height
        )
        self.pause_overlay = PauseOverlay(self)

        self.shoot_sound = arcade.load_sound(":resources:/sounds/laser1.wav")
        self.jump_sound = arcade.load_sound(":resources:/sounds/jump3.wav")
        self.hit_sound = arcade.load_sound(":resources:/sounds/hit1.wav")

        self._build_day_geometry()
        self._build_night_geometry()

        self._setup_physics()

    def _build_day_geometry(self):
        pass

    def _build_night_geometry(self):
        pass

    def _setup_physics(self):
        current_walls = self.wall_list_night if not self.time_system.is_day else self.wall_list
        self.physics_engine = arcade.PhysicsEnginePlatformer(
            self.player,
            current_walls,
            gravity_constant=self.gravity,
        )

    def on_show_view(self):
        bg_color = self.time_system.get_background_color()
        arcade.set_background_color(bg_color)

    def on_draw(self):
        self.clear()

        self.camera_system.use_game_camera()

        if self.time_system.is_day:
            self.wall_list.draw()
        else:
            self.wall_list_night.draw()

        self.collectible_list.draw()
        self.enemy_list.draw()
        self.player_list.draw()
        self.bullet_list.draw()

        self.camera_system.use_gui_camera()

        self.time_system.draw_overlay(self.window.width, self.window.height)

        self._draw_hud()

        self.pause_overlay.draw(self.window.width, self.window.height)

        if self.game_over:
            self._draw_game_over()
        elif self.level_complete:
            self._draw_level_complete()

    def _draw_hud(self):
        arcade.draw_lrbt_rectangle_filled(
            10, 10 + 200, self.window.height - 40, self.window.height - 20,
            arcade.color.DARK_RED
        )

        health_percentage = self.player.health / self.player.max_health
        arcade.draw_lrbt_rectangle_filled(
            10, 10 + (200 * health_percentage),
            self.window.height - 40, self.window.height - 20,
            arcade.color.GREEN
        )

        arcade.draw_lrbt_rectangle_outline(
            10, 210, self.window.height - 40, self.window.height - 20,
            arcade.color.WHITE, 2
        )

        arcade.draw_text(
            f"HP: {int(self.player.health)}/{self.player.max_health}",
            15, self.window.height - 35,
            arcade.color.WHITE, 14, bold=True
        )

        for i in range(self.player.lives):
            arcade.draw_text(
                "♥",
                10 + (i * 30), self.window.height - 65,
                arcade.color.RED, 20, bold=True
            )

        arcade.draw_text(
            f"Enemies: {len(self.enemy_list)}",
            10, self.window.height - 95,
            arcade.color.WHITE, 16, bold=True
        )

        arcade.draw_text(
            f"Kills: {self.enemy_kill_count}",
            10, self.window.height - 120,
            arcade.color.YELLOW, 16, bold=True
        )

        time_text = "DAY" if self.time_system.is_day else "NIGHT"
        arcade.draw_text(
            f"Time: {time_text}",
            self.window.width - 150, self.window.height - 30,
            arcade.color.YELLOW, 18, bold=True
        )

        if not self.pause_overlay.is_paused:
            arcade.draw_text(
                "WASD/Arrows: Move | Space: Jump | Mouse: Shoot | T: Day/Night | ESC: Pause",
                self.window.width / 2, 30,
                arcade.color.WHITE, 12, anchor_x="center",
                bold=True
            )

    def on_update(self, delta_time):
        if self.pause_overlay.is_paused or self.game_over or self.level_complete:
            return

        self.player.update(delta_time, self.keys_pressed)

        self.physics_engine.update()

        self.camera_system.update(self.player.center_x, self.player.center_y, delta_time)

        self.time_system.update(delta_time)

        for bullet in self.bullet_list:
            bullet.update(delta_time)

        for enemy in self.enemy_list:
            should_shoot = enemy.update(delta_time, self.player.center_x, self.player.center_y)
            if should_shoot:
                bullet = Bullet(
                    enemy.center_x, enemy.center_y,
                    self.player.center_x, self.player.center_y,
                    speed=400, damage=enemy.damage, is_player_bullet=False
                )
                self.bullet_list.append(bullet)

        self.player.update_animation(delta_time)

        self._check_collisions()

        if self.player.center_y < -100:
            if self.player.take_damage(100):
                self._game_over()
            else:
                self.player.center_x = 200
                self.player.center_y = 300

    def _check_collisions(self):
        for bullet in self.bullet_list:
            if bullet.is_player_bullet:
                hit_enemies = arcade.check_for_collision_with_list(bullet, self.enemy_list)
                for enemy in hit_enemies:
                    if enemy.take_damage(bullet.damage):
                        enemy.remove_from_sprite_lists()
                        self.enemy_kill_count += 1
                        arcade.play_sound(self.hit_sound)
                    bullet.remove_from_sprite_lists()
                    break

        for bullet in self.bullet_list:
            if not bullet.is_player_bullet:
                if arcade.check_for_collision(bullet, self.player):
                    if self.player.take_damage(bullet.damage):
                        self._game_over()
                    bullet.remove_from_sprite_lists()
                    arcade.play_sound(self.hit_sound)

        hit_enemies = arcade.check_for_collision_with_list(self.player, self.enemy_list)
        if hit_enemies:
            for enemy in hit_enemies:
                if self.player.take_damage(enemy.damage):
                    self._game_over()

    def on_mouse_press(self, x, y, button, modifiers):
        if self.pause_overlay.is_paused or self.game_over or self.level_complete:
            return

        if button == arcade.MOUSE_BUTTON_LEFT:
            if self.player.shoot():
                world_x, world_y = self.camera_system.mouse_coordinates_to_world(x, y)

                bullet = Bullet(
                    self.player.center_x,
                    self.player.center_y,
                    world_x,
                    world_y,
                )
                self.bullet_list.append(bullet)
                arcade.play_sound(self.shoot_sound)

    def on_key_press(self, key, modifiers):
        if self.game_over or self.level_complete:
            if key == arcade.key.ESCAPE:
                from src.windows.main_menu_view import MainMenuView
                menu_view = MainMenuView()
                self.window.show_view(menu_view)
                menu_view.setup()
                return
            elif key == arcade.key.R and self.game_over:
                self.__init__()
                self.setup()
                return

        self.keys_pressed.add(key)

        if key in [arcade.key.UP, arcade.key.W, arcade.key.SPACE]:
            if not self.pause_overlay.is_paused and self.physics_engine.can_jump():
                self.player.change_y = self.player.jump_speed
                arcade.play_sound(self.jump_sound)

        if key == arcade.key.ESCAPE:
            self.pause_overlay.toggle_pause()

        if key == arcade.key.T and not self.pause_overlay.is_paused:
            if self.time_system.toggle_time():
                self._setup_physics()
                arcade.set_background_color(self.time_system.get_background_color())

    def on_key_release(self, key, modifiers):
        if key in self.keys_pressed:
            self.keys_pressed.remove(key)

    def _game_over(self):
        self.game_over = True

    def _level_complete(self):
        self.level_complete = True

    def _draw_game_over(self):
        arcade.draw_lrbt_rectangle_filled(
            0, self.window.width, 0, self.window.height,
            (0, 0, 0, 200)
        )

        arcade.draw_text(
            "GAME OVER",
            self.window.width / 2,
            self.window.height / 2 + 50,
            arcade.color.RED,
            font_size=60,
            anchor_x="center",
            bold=True
        )

        arcade.draw_text(
            f"Enemies Killed: {self.enemy_kill_count}",
            self.window.width / 2,
            self.window.height / 2 - 30,
            arcade.color.WHITE,
            font_size=24,
            anchor_x="center"
        )

        arcade.draw_text(
            "Press ESC to return to menu | Press R to restart",
            self.window.width / 2,
            self.window.height / 2 - 80,
            arcade.color.YELLOW,
            font_size=18,
            anchor_x="center"
        )

    def _draw_level_complete(self):
        arcade.draw_lrbt_rectangle_filled(
            0, self.window.width, 0, self.window.height,
            (0, 0, 0, 200)
        )

        arcade.draw_text(
            "LEVEL COMPLETE!",
            self.window.width / 2,
            self.window.height / 2 + 50,
            arcade.color.GOLD,
            font_size=60,
            anchor_x="center",
            bold=True
        )

        arcade.draw_text(
            f"Enemies Killed: {self.enemy_kill_count}",
            self.window.width / 2,
            self.window.height / 2 - 30,
            arcade.color.WHITE,
            font_size=24,
            anchor_x="center"
        )

        arcade.draw_text(
            "Press ESC to return to menu",
            self.window.width / 2,
            self.window.height / 2 - 80,
            arcade.color.YELLOW,
            font_size=18,
            anchor_x="center"
        )
