import arcade
from src.game.entities.player import Player
from src.game.entities.enemy import Enemy
from src.game.entities.game_objects import Portal, Checkpoint, Shop, Coin, WaterHazard, Decoration
from src.game.systems.camera import CameraSystem
from src.game.systems.pause import PauseOverlay
from src.game.systems.resource_manager import ResourceManager
from src.game.systems.game_ui import GameUI
from src import settings

class ModernLevel(arcade.View):
    def __init__(self):
        super().__init__()

        self.player_list = None
        self.wall_list = None
        self.enemy_list = None
        self.portal_list = None
        self.checkpoint_list = None
        self.shop_list = None
        self.coin_list = None
        self.water_list = None
        self.decoration_list = None

        self.player = None
        self.physics_engine = None

        self.camera_system = None
        self.pause_overlay = None
        self.resource_manager = ResourceManager()
        self.game_ui = None

        self.keys_pressed = set()

        self.level_width = 4000
        self.level_height = 1000
        self.gravity = 0.5

        self.game_over = False
        self.level_complete = False

        self.active_checkpoint = None
        self.checkpoint_position = (200, 200)

        self.sword_sound = None
        self.jump_sound = None
        self.coin_sound = None

        self.background_texture = None
        self.next_level_class = None
        self.background_sprites = []

    def setup(self):
        self.resource_manager.load_all()

        self.player_list = arcade.SpriteList()
        self.wall_list = arcade.SpriteList(use_spatial_hash=True)
        self.enemy_list = arcade.SpriteList()
        self.portal_list = arcade.SpriteList()
        self.checkpoint_list = arcade.SpriteList()
        self.shop_list = arcade.SpriteList()
        self.coin_list = arcade.SpriteList()
        self.water_list = arcade.SpriteList()
        self.decoration_list = arcade.SpriteList()

        self.player = Player()
        self.player.center_x = self.checkpoint_position[0]
        self.player.center_y = self.checkpoint_position[1]
        self.player.load_textures(self.resource_manager)
        self.player_list.append(self.player)

        self.camera_system = CameraSystem(
            self.window.width,
            self.window.height,
            self.level_width,
            self.level_height
        )
        self.pause_overlay = PauseOverlay(self)
        self.game_ui = GameUI(self.resource_manager)

        try:
            self.sword_sound = arcade.load_sound(str(settings.AUDIO_DIR / "sword.mp3"))
        except:
            self.sword_sound = None

        try:
            self.jump_sound = arcade.load_sound(":resources:/sounds/jump3.wav")
        except:
            self.jump_sound = None

        try:
            self.coin_sound = arcade.load_sound(":resources:/sounds/coin1.wav")
        except:
            self.coin_sound = None

        self._build_level()

        self.physics_engine = arcade.PhysicsEnginePlatformer(
            self.player,
            self.wall_list,
            gravity_constant=self.gravity,
        )

    def _build_level(self):
        pass

    def _create_platform(self, x, y, width, tile_texture=None):
        tile_size = 32
        for i in range(width):
            wall = arcade.Sprite()
            wall.center_x = x + (i * tile_size)
            wall.center_y = y
            wall.width = tile_size
            wall.height = tile_size
            if tile_texture:
                wall.texture = tile_texture
            else:
                wall.color = arcade.color.DARK_GREEN
            self.wall_list.append(wall)

    def _create_ground(self, start_x, end_x, y=64):
        tile_size = 32
        for x in range(start_x, end_x, tile_size):
            wall = arcade.Sprite()
            wall.center_x = x
            wall.center_y = y / 2
            wall.width = tile_size
            wall.height = tile_size
            wall.color = arcade.color.BROWN
            self.wall_list.append(wall)

    def _add_checkpoint(self, x, y):
        checkpoint = Checkpoint(x, y)
        texture = self.resource_manager.objects.get("checkpoint")
        if texture:
            checkpoint.texture = texture
        else:
            checkpoint.color = arcade.color.GREEN
        self.checkpoint_list.append(checkpoint)

    def _add_shop(self, x, y):
        shop = Shop(x, y)
        texture = self.resource_manager.objects.get("shop")
        if texture:
            shop.texture = texture
        else:
            shop.color = arcade.color.RED
        self.shop_list.append(shop)

    def _add_portal(self, x, y):
        portal = Portal(x, y, self.next_level_class)
        portal_frames = [
            self.resource_manager.get_portal_frame(i) for i in range(4)
            if self.resource_manager.get_portal_frame(i)
        ]
        if portal_frames:
            portal.set_frames(portal_frames)
        else:
            portal.color = arcade.color.BLUE
        self.portal_list.append(portal)

    def _add_coins(self, x, y, count=1, spacing=50):
        coin_frames = [
            self.resource_manager.get_coin_frame(i) for i in range(7)
            if self.resource_manager.get_coin_frame(i)
        ]

        for i in range(count):
            coin = Coin(x + (i * spacing), y)
            if coin_frames:
                coin.set_frames(coin_frames)
            else:
                coin.color = arcade.color.YELLOW
            self.coin_list.append(coin)

    def _add_water(self, x, y, width, height=100):
        water = WaterHazard(x, y, width, height)
        texture = self.resource_manager.objects.get("water")
        if texture:
            water.texture = texture
        else:
            water.color = arcade.color.BLUE
        self.water_list.append(water)

    def _add_enemy(self, x, y, enemy_sprite="normal"):
        enemy = Enemy(x, y, enemy_type="patrol")
        texture = self.resource_manager.enemy_sprites.get(enemy_sprite)
        if texture:
            enemy.texture = texture
        enemy.scale = 2.0
        self.enemy_list.append(enemy)

    def _add_decoration(self, x, y, decoration_key, scale=1.0):
        texture = self.resource_manager.decorations.get(decoration_key)
        if texture:
            decoration = Decoration(x, y, texture, scale)
            self.decoration_list.append(decoration)

    def _setup_background(self, background_key="background1"):
        self.background_sprites.clear()
        bg_texture = self.resource_manager.objects.get(background_key)

        if bg_texture:
            bg_width = bg_texture.width
            bg_height = bg_texture.height

            num_horizontal = (self.level_width // bg_width) + 2
            num_vertical = (self.level_height // bg_height) + 2

            for i in range(num_horizontal):
                for j in range(num_vertical):
                    bg_sprite = arcade.Sprite()
                    bg_sprite.texture = bg_texture
                    bg_sprite.center_x = i * bg_width + bg_width / 2
                    bg_sprite.center_y = j * bg_height + bg_height / 2
                    self.background_sprites.append(bg_sprite)

    def on_show_view(self):
        arcade.set_background_color(arcade.color.SKY_BLUE)

    def on_draw(self):
        self.clear()

        self.camera_system.use_game_camera()

        for bg_sprite in self.background_sprites:
            bg_sprite.draw()

        self.decoration_list.draw()
        self.wall_list.draw()
        self.water_list.draw()
        self.coin_list.draw()
        self.checkpoint_list.draw()
        self.shop_list.draw()
        self.portal_list.draw()
        self.enemy_list.draw()
        self.player_list.draw()

        if self.player:
            self.player.draw_weapon()

        self.camera_system.use_gui_camera()

        self.game_ui.draw(self.player, self.window.width, self.window.height)

        arcade.draw_text(
            "WASD: Move | SPACE: Jump | Left Click: Attack | E: Shop | ESC: Pause",
            self.window.width / 2, 30,
            arcade.color.WHITE, 12, anchor_x="center", bold=True
        )

        self.pause_overlay.draw(self.window.width, self.window.height)

        if self.game_over:
            self._draw_game_over()
        elif self.level_complete:
            self._draw_level_complete()

    def on_update(self, delta_time):
        if self.pause_overlay.is_paused or self.game_over or self.level_complete:
            return

        self.player.update(delta_time, self.keys_pressed)
        self.physics_engine.update()
        self.camera_system.update(self.player.center_x, self.player.center_y, delta_time)
        self.game_ui.update(delta_time)

        self.player.update_animation(delta_time)

        for enemy in self.enemy_list:
            enemy.update(delta_time, self.player.center_x, self.player.center_y)

        for portal in self.portal_list:
            portal.update(delta_time)

        for coin in self.coin_list:
            coin.update(delta_time)

        self._check_collisions()

        if self.player.center_y < -100:
            if self.player.take_damage(3):
                self._game_over()
            else:
                self.player.center_x = self.checkpoint_position[0]
                self.player.center_y = self.checkpoint_position[1]

    def _check_collisions(self):
        coin_hits = arcade.check_for_collision_with_list(self.player, self.coin_list)
        for coin in coin_hits:
            self.player.add_coins(coin.value)
            coin.remove_from_sprite_lists()
            if self.coin_sound:
                arcade.play_sound(self.coin_sound)

        checkpoint_hits = arcade.check_for_collision_with_list(self.player, self.checkpoint_list)
        for checkpoint in checkpoint_hits:
            if checkpoint.activate():
                self.checkpoint_position = (checkpoint.center_x, checkpoint.center_y)
                self.active_checkpoint = checkpoint

        portal_hits = arcade.check_for_collision_with_list(self.player, self.portal_list)
        if portal_hits:
            portal = portal_hits[0]
            if portal.next_level_class:
                next_level = portal.next_level_class()
                self.window.show_view(next_level)
                next_level.setup()
            else:
                self._level_complete()

        water_hits = arcade.check_for_collision_with_list(self.player, self.water_list)
        if water_hits:
            if self.player.take_damage(3):
                self._game_over()
            else:
                self.player.center_x = self.checkpoint_position[0]
                self.player.center_y = self.checkpoint_position[1]

        if self.player.is_attacking:
            attack_range = 80
            for enemy in self.enemy_list:
                distance = abs(self.player.center_x - enemy.center_x)
                if distance < attack_range:
                    if enemy.take_damage(self.player.attack_damage):
                        enemy.remove_from_sprite_lists()

        enemy_hits = arcade.check_for_collision_with_list(self.player, self.enemy_list)
        if enemy_hits and not self.player.is_invulnerable:
            if self.player.take_damage():
                self._game_over()

    def on_mouse_press(self, x, y, button, modifiers):
        if self.pause_overlay.is_paused or self.game_over or self.level_complete:
            return

        if button == arcade.MOUSE_BUTTON_LEFT:
            if self.player.attack():
                if self.sword_sound:
                    arcade.play_sound(self.sword_sound)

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
                if self.jump_sound:
                    arcade.play_sound(self.jump_sound)

        if key == arcade.key.ESCAPE:
            self.pause_overlay.toggle_pause()

        if key == arcade.key.E:
            shop_hits = arcade.check_for_collision_with_list(self.player, self.shop_list)
            if shop_hits:
                self._open_shop()

    def on_key_release(self, key, modifiers):
        if key in self.keys_pressed:
            self.keys_pressed.remove(key)

    def _open_shop(self):
        pass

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
            "Press ESC to return to menu",
            self.window.width / 2,
            self.window.height / 2 - 80,
            arcade.color.YELLOW,
            font_size=18,
            anchor_x="center"
        )
