import arcade
from src import settings
import random
from src.game.levels.platformer_level import game_state, crop_transparent, GameOverView

TILE_SIZE = 32
PLAYER_SCALE = 0.7
GRAVITY = 1.0
PLAYER_JUMP_SPEED = 16
PLAYER_MOVE_SPEED = 5

class PlatformerLevel2(arcade.View):

    def __init__(self, reset_state=False):
        super().__init__()

        self.scene = None
        self.player = None
        self.physics_engine = None

        self.camera = None
        self.gui_camera = None

        self.coins = game_state.coins
        self.lives = game_state.lives

        self.keys_pressed = set()
        self.facing_right = True

        self.player_textures = {"idle": [], "walk": [], "jump": [], "attack": []}
        self.animation_timer = 0

        self.is_attacking = False
        self.attack_timer = 0
        self.attack_cooldown = 0
        self.sword_hitbox = None

        self.sword_sprite = None
        self.sword_texture = None

        self.coin_textures = []
        self.coin_frame = 0
        self.coin_timer = 0

        self.portal_textures = []
        self.portal_frame = 0
        self.portal_timer = 0

        self.grass_top = None
        self.dirt_texture = None

        self.mob_texture = None
        self.mob2_texture = None
        self.boss_texture = None
        self.shop_texture = None
        self.background_texture = None
        self.background_sprite_fixed = None
        self.pistol_texture = None
        self.minigun_texture = None
        self.heart_texture = None

        self.weapon_sprite = None

        self.level_width = 3500
        self.level_height = 1000

        self.current_weapon = game_state.current_weapon
        self.pistol_ammo = game_state.pistol_ammo
        self.shoot_cooldown = 0

        self.shop_open = False
        self.near_shop = False

        self.bullets = None
        self.boss_bullets = None

        self.mobs_killed = 0
        self.total_mobs = 0
        self.boss_spawned = False
        self.boss_killed = False
        self.portal_spawned = False

        self.boss_sprite = None
        self.boss_shoot_timer = 0
        self.rain_list = None
        try:
            self.coin_sound = arcade.load_sound(":resources:/sounds/coin1.wav")
        except:
            self.coin_sound = None

    def setup(self):
        self.camera = arcade.Camera2D()
        self.gui_camera = arcade.Camera2D()

        self.scene = arcade.Scene()
        self.scene.add_sprite_list("Background")
        self.scene.add_sprite_list("Platforms")
        self.scene.add_sprite_list("Coins")
        self.scene.add_sprite_list("Enemies")
        self.scene.add_sprite_list("Boss")
        self.scene.add_sprite_list("Portal")
        self.scene.add_sprite_list("Shop")
        self.scene.add_sprite_list("Player")
        self.scene.add_sprite_list("Sword")
        self.scene.add_sprite_list("Bullets")
        self.scene.add_sprite_list("BossBullets")

        self.bullets = self.scene["Bullets"]
        self.boss_bullets = self.scene["BossBullets"]

        self._load_all_sprites()
        self._create_player()
        self._create_background()
        self._build_level()
        self._add_shop()
        self._add_enemies()
        self._create_rain()

        self.physics_engine = arcade.PhysicsEnginePlatformer(
            self.player,
            platforms=self.scene["Platforms"],
            gravity_constant=GRAVITY
        )

    def _load_all_sprites(self):
        img = settings.IMAGES_DIR

        for i, name in enumerate(["idle", "walk", "jump", "attack"], 1):
            path = img / f"player{i}.png"
            if path.exists():
                tex = arcade.load_texture(str(path))
                self.player_textures[name].append(tex)
                self.player_textures[name].append(tex.flip_left_right())

        coins_path = img / "coins.png"
        if coins_path.exists():
            tex = arcade.load_texture(str(coins_path))
            self.coin_textures.append(crop_transparent(tex))

        portal_path = img / "portal.png"
        if portal_path.exists():
            full = arcade.load_texture(str(portal_path))
            w = full.width // 4
            for i in range(4):
                try:
                    self.portal_textures.append(full.crop(i * w, 0, w, full.height))
                except:
                    pass

        tiles_path = img / "tiles.png"
        if tiles_path.exists():
            full = arcade.load_texture(str(tiles_path))
            try:
                self.grass_top = full.crop(0, 0, 64, 64)
                self.dirt_texture = full.crop(64, 64, 64, 64)
            except:
                pass

        sword_path = img / "sword.png"
        if sword_path.exists():
            self.sword_texture = arcade.load_texture(str(sword_path))

        for name in ["mob", "mob2", "boss", "shop", "heart"]:
            path = img / f"{name}.png"
            if path.exists():
                tex = arcade.load_texture(str(path))
                setattr(self, f"{name}_texture", crop_transparent(tex))

        pistol_path = img / "pistol.png"
        if pistol_path.exists():
            self.pistol_texture = arcade.load_texture(str(pistol_path))

        minigun_path = img / "minigun.png"
        if minigun_path.exists():
            self.minigun_texture = arcade.load_texture(str(minigun_path))

        bg_path = img / "background3.webp"
        if not bg_path.exists():
            bg_path = img / "backgraund2.png"
        if bg_path.exists():
            self.background_texture = arcade.load_texture(str(bg_path))

    def _create_rain(self):
        self.rain_list = arcade.SpriteList()
        for i in range(80):
            drop = arcade.SpriteSolidColor(2, random.randint(10, 20), arcade.color.LIGHT_BLUE)
            drop.center_x = random.randint(0, self.window.width)
            drop.center_y = random.randint(0, self.window.height)
            drop.change_y = -random.randint(5, 10)
            self.rain_list.append(drop)

    def _create_background(self):
        if self.background_texture:
            self.background_sprite_fixed = arcade.SpriteList()
            bg = arcade.Sprite(self.background_texture)
            bg.width = self.window.width
            bg.height = self.window.height
            bg.center_x = self.window.width / 2
            bg.center_y = self.window.height / 2
            self.background_sprite_fixed.append(bg)

    def _create_player(self):
        if self.player_textures["idle"]:
            self.player = arcade.Sprite()
            self.player.texture = self.player_textures["idle"][0]
            self.player.scale = PLAYER_SCALE
        else:
            self.player = arcade.SpriteSolidColor(30, 50, arcade.color.BLUE)

        self.player.center_x = 100
        self.player.center_y = 150
        self.scene.add_sprite("Player", self.player)

        if self.sword_texture:
            self.sword_sprite = arcade.Sprite()
            self.sword_sprite.texture = self.sword_texture
            self.sword_sprite.scale = 0.12
            self.sword_sprite.visible = False
            self.scene.add_sprite("Sword", self.sword_sprite)

        self.weapon_sprite = arcade.Sprite()
        if self.current_weapon == "pistol" and self.pistol_texture:
            self.weapon_sprite.texture = self.pistol_texture
            self.weapon_sprite.scale = 0.35
        elif self.current_weapon == "minigun" and self.minigun_texture:
            self.weapon_sprite.texture = self.minigun_texture
            self.weapon_sprite.scale = 0.15
        elif self.pistol_texture:
            self.weapon_sprite.texture = self.pistol_texture
            self.weapon_sprite.scale = 0.35
        self.weapon_sprite.visible = False
        self.scene.add_sprite("Sword", self.weapon_sprite)

    def _add_block(self, x, y, is_grass=True):
        plat = arcade.Sprite()
        if is_grass and self.grass_top:
            plat.texture = self.grass_top
        elif self.dirt_texture:
            plat.texture = self.dirt_texture
        else:
            color = arcade.color.FOREST_GREEN if is_grass else arcade.color.DARK_BROWN
            plat = arcade.SpriteSolidColor(TILE_SIZE, TILE_SIZE, color)
        plat.center_x = x
        plat.center_y = y
        plat.scale = 0.5
        self.scene.add_sprite("Platforms", plat)

    def _build_level(self):
        ground_y = 96

        for x in range(0, self.level_width, TILE_SIZE):
            self._add_block(x + TILE_SIZE//2, ground_y, is_grass=True)
            self._add_block(x + TILE_SIZE//2, ground_y - TILE_SIZE, is_grass=False)

        platforms = [
            (200, 180, 5),
            (450, 220, 4),
            (700, 200, 5),

            (1000, 220, 6),
            (1300, 240, 5),
            (1600, 220, 6),

            (1950, 200, 8),
            (2250, 200, 8),
        ]

        for px, py, width in platforms:
            for i in range(width):
                self._add_block(px + i * TILE_SIZE + TILE_SIZE//2, py, is_grass=True)

        coin_positions = [
            (230, 240), (260, 240), (290, 240),
            (480, 280), (510, 280),
            (730, 260), (760, 260),
            (1050, 280), (1350, 300), (1650, 280),
            (2000, 260), (2100, 260), (2300, 260), (2400, 260),
        ]

        for cx, cy in coin_positions:
            coin = arcade.Sprite()
            if self.coin_textures:
                coin.texture = self.coin_textures[0]
                coin.scale = 0.08
            else:
                coin = arcade.SpriteSolidColor(20, 20, arcade.color.GOLD)
            coin.center_x = cx
            coin.center_y = cy
            self.scene.add_sprite("Coins", coin)

    def _add_shop(self):
        if self.shop_texture:
            shop = arcade.Sprite()
            shop.texture = self.shop_texture
            shop.scale = 0.22
            shop.center_x = 80
            shop.center_y = 115
            self.scene.add_sprite("Shop", shop)

    def _add_enemies(self):
        mob_positions = [
            (250, 240), (320, 240),
            (480, 280), (560, 280),
            (730, 260), (800, 260),
            (1050, 280), (1120, 280),
            (1350, 300), (1420, 300),
            (1650, 280), (1720, 280),
            (2000, 260), (2100, 260), (2200, 260),
        ]

        self.total_mobs = len(mob_positions)

        for idx, (ex, ey) in enumerate(mob_positions):
            texture = self.mob2_texture if self.mob2_texture else self.mob_texture
            if texture:
                enemy = arcade.Sprite()
                enemy.texture = texture
                enemy.scale = 0.23
                enemy.center_x = ex
                enemy.center_y = ey
                initial_direction = 1 if idx % 2 == 0 else -1
                enemy.properties = {"direction": initial_direction, "speed": 1.2, "start_x": ex, "health": 1}
                self.scene.add_sprite("Enemies", enemy)

    def _spawn_boss(self):
        if self.boss_texture and not self.boss_spawned:
            self.boss_spawned = True
            self.boss_sprite = arcade.Sprite()
            self.boss_sprite.texture = self.boss_texture
            self.boss_sprite.scale = 0.3
            self.boss_sprite.center_x = 2350
            self.boss_sprite.center_y = 280
            self.boss_sprite.properties = {"health": 4, "direction": 1, "speed": 1.2, "start_x": 2350, "aggressive": False}
            self.scene.add_sprite("Boss", self.boss_sprite)

            for i in range(6):
                self._add_block(2000 + i * TILE_SIZE + TILE_SIZE//2, 320, is_grass=True)
            for i in range(4):
                self._add_block(2050 + i * TILE_SIZE + TILE_SIZE//2, 400, is_grass=True)

    def _spawn_portal(self):
        if not self.portal_spawned and self.boss_killed:
            self.portal_spawned = True
            portal = arcade.Sprite()
            if self.portal_textures:
                portal.texture = self.portal_textures[0]
                portal.scale = 0.4
            else:
                portal = arcade.SpriteSolidColor(50, 80, arcade.color.PURPLE)
            portal.center_x = 2450
            portal.center_y = 280
            self.scene.add_sprite("Portal", portal)

    def on_show_view(self):
        arcade.set_background_color((80, 60, 40))

    def on_draw(self):
        self.clear()

        self.gui_camera.use()
        if self.background_sprite_fixed:
            self.background_sprite_fixed.draw()

        if self.rain_list:
            self.rain_list.draw()

        self.camera.use()

        self.scene["Platforms"].draw()
        self.scene["Coins"].draw()
        self.scene["Shop"].draw()
        self.scene["Enemies"].draw()
        self.scene["Boss"].draw()
        self.scene["Portal"].draw()
        self.scene["Player"].draw()
        self.scene["BossBullets"].draw()

        if self.is_attacking and self.current_weapon == "sword":
            self.scene["Sword"].draw()
        elif self.weapon_sprite and self.weapon_sprite.visible:
            self.scene["Sword"].draw()

        self.scene["Bullets"].draw()

        self.gui_camera.use()

        arcade.draw_text("УРОВЕНЬ 2", self.window.width // 2, self.window.height - 25,
                        arcade.color.GOLD, 16, anchor_x="center", bold=True)

        for i in range(self.lives):
            arcade.draw_text("♥", 20 + i * 35, self.window.height - 55, arcade.color.RED, 28, bold=True)

        arcade.draw_text(f"Coins: {self.coins}", 20, self.window.height - 90, arcade.color.GOLD, 18, bold=True)

        weapon_name = {"sword": "Меч", "pistol": "Пистолет", "minigun": "Миниган"}.get(self.current_weapon, self.current_weapon)
        arcade.draw_text(f"[{weapon_name}]", 20, self.window.height - 115, arcade.color.WHITE, 14)

        if self.current_weapon == "pistol":
            arcade.draw_text(f"Патроны: {self.pistol_ammo}/30", 20, self.window.height - 135, arcade.color.LIGHT_GRAY, 12)
        elif self.current_weapon == "minigun":
            arcade.draw_text("Патроны: ∞", 20, self.window.height - 135, arcade.color.LIGHT_GRAY, 12)

        mobs_left = self.total_mobs - self.mobs_killed
        if not self.boss_spawned:
            arcade.draw_text(f"Мобы: {mobs_left}/{self.total_mobs}", self.window.width - 150, self.window.height - 55, arcade.color.WHITE, 16)
        elif self.boss_sprite and not self.boss_killed:
            boss_hp = self.boss_sprite.properties["health"]
            arcade.draw_text(f"БОСС: {boss_hp}/4", self.window.width - 150, self.window.height - 55, arcade.color.ORANGE, 16, bold=True)

        if self.near_shop and not self.shop_open:
            arcade.draw_text("[E] Магазин", self.window.width // 2, 80, arcade.color.YELLOW, 18, anchor_x="center", bold=True)

        if self.shop_open:
            self._draw_shop_menu()

    def _draw_shop_menu(self):
        w, h = 320, 280
        cx, cy = self.window.width // 2, self.window.height // 2

        arcade.draw_lbwh_rectangle_filled(cx - w//2, cy - h//2, w, h, (30, 30, 30, 240))
        arcade.draw_lbwh_rectangle_outline(cx - w//2, cy - h//2, w, h, arcade.color.GOLD, 3)

        arcade.draw_text("МАГАЗИН", cx, cy + 110, arcade.color.GOLD, 22, anchor_x="center", bold=True)
        arcade.draw_text(f"Монеты: {self.coins}", cx, cy + 80, arcade.color.WHITE, 14, anchor_x="center")

        p_col = arcade.color.GREEN if self.coins >= 20 else arcade.color.RED
        m_col = arcade.color.GREEN if self.coins >= 55 else arcade.color.RED
        h_col = arcade.color.GREEN if self.coins >= 50 and self.lives < 5 else arcade.color.RED

        arcade.draw_text("[1] Пистолет - 20 монет", cx, cy + 40, p_col, 14, anchor_x="center")
        arcade.draw_text("[2] Миниган - 55 монет", cx, cy + 10, m_col, 14, anchor_x="center")
        arcade.draw_text(f"[3] +1 Сердце - 50 монет ({self.lives}/5)", cx, cy - 20, h_col, 14, anchor_x="center")
        arcade.draw_text("[E] Закрыть", cx, cy - 110, arcade.color.LIGHT_GRAY, 12, anchor_x="center")

    def on_update(self, delta_time):
        if self.shop_open or self.physics_engine is None:
            return

        if self.rain_list:
            for drop in self.rain_list:
                drop.center_y += drop.change_y
                if drop.center_y < 0:
                    drop.center_y = self.window.height
                    drop.center_x = random.randint(0, self.window.width)

        self.physics_engine.update()

        self.player.change_x = 0
        moving = False

        if arcade.key.A in self.keys_pressed or arcade.key.LEFT in self.keys_pressed:
            self.player.change_x = -PLAYER_MOVE_SPEED
            self.facing_right = False
            moving = True
        if arcade.key.D in self.keys_pressed or arcade.key.RIGHT in self.keys_pressed:
            self.player.change_x = PLAYER_MOVE_SPEED
            self.facing_right = True
            moving = True

        self.animation_timer += delta_time
        if self.animation_timer > 0.12:
            self.animation_timer = 0
            tex_idx = 0 if self.facing_right else 1
            if not self.physics_engine.can_jump() and self.player_textures["jump"]:
                self.player.texture = self.player_textures["jump"][tex_idx]
            elif moving and self.player_textures["walk"]:
                self.player.texture = self.player_textures["walk"][tex_idx]
            elif self.player_textures["idle"]:
                self.player.texture = self.player_textures["idle"][tex_idx]

        if self.is_attacking:
            self.attack_timer += delta_time
            if self.attack_timer > 0.35:
                self.is_attacking = False
                if self.sword_sprite:
                    self.sword_sprite.visible = False

        if self.weapon_sprite and self.current_weapon != "sword":
            self.weapon_sprite.visible = True
            offset = 35 if self.facing_right else -35
            self.weapon_sprite.center_x = self.player.center_x + offset
            self.weapon_sprite.center_y = self.player.center_y - 5
            self.weapon_sprite.angle = 0 if self.facing_right else 180

        if self.sword_sprite and self.is_attacking and self.current_weapon == "sword":
            self.sword_sprite.visible = True
            offset = 50 if self.facing_right else -50
            self.sword_sprite.center_x = self.player.center_x + offset
            self.sword_sprite.center_y = self.player.center_y
            self.sword_sprite.angle = -30 if self.facing_right else 210

            sword_range = 70
            for enemy in list(self.scene["Enemies"]):
                dist = abs(enemy.center_x - self.player.center_x)
                dist_y = abs(enemy.center_y - self.player.center_y)
                if dist < sword_range and dist_y < 50:
                    if (self.facing_right and enemy.center_x > self.player.center_x) or \
                       (not self.facing_right and enemy.center_x < self.player.center_x):
                        enemy.properties["health"] -= 1
                        if enemy.properties["health"] <= 0:
                            enemy.remove_from_sprite_lists()
                            self.coins += 7
                            self.mobs_killed += 1

            if self.boss_sprite and not self.boss_killed:
                dist = abs(self.boss_sprite.center_x - self.player.center_x)
                dist_y = abs(self.boss_sprite.center_y - self.player.center_y)
                if dist < sword_range and dist_y < 60:
                    if (self.facing_right and self.boss_sprite.center_x > self.player.center_x) or \
                       (not self.facing_right and self.boss_sprite.center_x < self.player.center_x):
                        self.boss_sprite.properties["health"] -= 1
                        if self.boss_sprite.properties["health"] <= 0:
                            self.boss_sprite.remove_from_sprite_lists()
                            self.boss_killed = True
                            self.coins += 30

        if self.attack_cooldown > 0:
            self.attack_cooldown -= delta_time
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= delta_time

        for bullet in list(self.bullets):
            bullet.center_x += bullet.change_x
            if bullet.center_x < 0 or bullet.center_x > self.level_width:
                bullet.remove_from_sprite_lists()
                continue

            for enemy in arcade.check_for_collision_with_list(bullet, self.scene["Enemies"]):
                bullet.remove_from_sprite_lists()
                enemy.properties["health"] -= 1
                if enemy.properties["health"] <= 0:
                    enemy.remove_from_sprite_lists()
                    self.coins += 7
                    self.mobs_killed += 1
                break

            if self.boss_sprite and not self.boss_killed:
                if arcade.check_for_collision(bullet, self.boss_sprite):
                    bullet.remove_from_sprite_lists()
                    self.boss_sprite.properties["health"] -= 1
                    if self.boss_sprite.properties["health"] <= 0:
                        self.boss_sprite.remove_from_sprite_lists()
                        self.boss_killed = True
                        self.coins += 30

        for bullet in list(self.boss_bullets):
            bullet.center_x += bullet.change_x
            bullet.center_y += bullet.change_y
            if bullet.center_x < 0 or bullet.center_x > self.level_width or bullet.center_y < 0:
                bullet.remove_from_sprite_lists()
            elif arcade.check_for_collision(bullet, self.player):
                bullet.remove_from_sprite_lists()
                self.lives -= 1
                if self.lives <= 0:
                    self._game_over()

        if self.mobs_killed >= self.total_mobs and not self.boss_spawned:
            self._spawn_boss()

        if self.boss_killed and not self.portal_spawned:
            self._spawn_portal()

        if self.boss_sprite and not self.boss_killed:
            props = self.boss_sprite.properties

            player_on_boss_platform = self.player.center_y > 550 and self.player.center_x > 2900

            if player_on_boss_platform:
                props["aggressive"] = True
                if self.player.center_x < self.boss_sprite.center_x:
                    self.boss_sprite.center_x -= props["speed"]
                    self.boss_sprite.texture = self.boss_texture.flip_horizontally()
                else:
                    self.boss_sprite.center_x += props["speed"]
                    self.boss_sprite.texture = self.boss_texture

                self.boss_sprite.center_x = max(3000, min(3400, self.boss_sprite.center_x))
            else:
                self.boss_sprite.center_x += props["speed"] * props["direction"] * 0.3
                if props["direction"] < 0:
                    self.boss_sprite.texture = self.boss_texture.flip_horizontally()
                else:
                    self.boss_sprite.texture = self.boss_texture

                if self.boss_sprite.center_x > props["start_x"] + 100:
                    props["direction"] = -1
                elif self.boss_sprite.center_x < props["start_x"] - 100:
                    props["direction"] = 1

            self.boss_shoot_timer += delta_time
            shoot_interval = 1.2 if player_on_boss_platform else 2.0
            if self.boss_shoot_timer > shoot_interval:
                self.boss_shoot_timer = 0
                self._boss_shoot()

        self.portal_timer += delta_time
        if self.portal_timer > 0.15 and self.portal_textures:
            self.portal_timer = 0
            self.portal_frame = (self.portal_frame + 1) % len(self.portal_textures)
            for portal in self.scene["Portal"]:
                portal.texture = self.portal_textures[self.portal_frame]

        for enemy in self.scene["Enemies"]:
            props = enemy.properties
            enemy.center_x += props["speed"] * props["direction"]

            enemy.center_y -= 2
            on_ground = arcade.check_for_collision_with_list(enemy, self.scene["Platforms"])
            if on_ground:
                enemy.center_y += 2

            look_dist = 20 * props["direction"]
            enemy.center_x += look_dist
            enemy.center_y -= 10
            is_over_platform = arcade.check_for_collision_with_list(enemy, self.scene["Platforms"])
            enemy.center_x -= look_dist
            enemy.center_y += 10

            if not is_over_platform or \
               enemy.center_x > props["start_x"] + 100 or \
               enemy.center_x < props["start_x"] - 100:
                props["direction"] *= -1

            base_tex = self.mob2_texture if enemy.texture == self.mob2_texture else self.mob_texture
            if props["direction"] < 0:
                enemy.texture = base_tex.flip_horizontally()
            else:
                enemy.texture = base_tex

        for coin in arcade.check_for_collision_with_list(self.player, self.scene["Coins"]):
            coin.remove_from_sprite_lists()
            self.coins += 1
            if self.coin_sound:
                arcade.play_sound(self.coin_sound, 0.3)

        self.near_shop = len(arcade.check_for_collision_with_list(self.player, self.scene["Shop"])) > 0

        for enemy in arcade.check_for_collision_with_list(self.player, self.scene["Enemies"]):
            self.lives -= 1
            self.player.center_x = 100
            self.player.center_y = 150
            if self.lives <= 0:
                self._game_over()
            break

        if self.boss_sprite and not self.boss_killed:
            if arcade.check_for_collision(self.player, self.boss_sprite):
                if self.player.center_x < self.boss_sprite.center_x:
                    self.player.center_x -= 80
                else:
                    self.player.center_x += 80
                self.player.center_y += 30

        if arcade.check_for_collision_with_list(self.player, self.scene["Portal"]):
            self._level_complete()

        if self.player.center_y < -50:
            self.lives -= 1
            if self.lives <= 0:
                self._game_over()
            else:
                self.player.center_x = 100
                self.player.center_y = 150

        self._update_camera()

    def _boss_shoot(self):
        if not self.boss_sprite:
            return

        dx = self.player.center_x - self.boss_sprite.center_x
        dy = self.player.center_y - self.boss_sprite.center_y
        dist = max(1, (dx**2 + dy**2)**0.5)
        speed = 5

        bullet = arcade.SpriteSolidColor(15, 8, arcade.color.RED)
        bullet.center_x = self.boss_sprite.center_x
        bullet.center_y = self.boss_sprite.center_y
        bullet.change_x = (dx / dist) * speed
        bullet.change_y = (dy / dist) * speed
        self.boss_bullets.append(bullet)

    def _update_camera(self):
        cx = max(self.window.width / 2, min(self.player.center_x, self.level_width - self.window.width / 2))
        cy = max(self.window.height / 2, min(self.player.center_y, self.level_height - self.window.height / 2))
        self.camera.position = (cx, cy)

    def _shoot(self):
        if self.current_weapon == "pistol" and self.pistol_ammo > 0 and self.shoot_cooldown <= 0:
            self._create_bullet(12)
            self.pistol_ammo -= 1
            self.shoot_cooldown = 0.5
            self._show_weapon()
        elif self.current_weapon == "minigun" and self.shoot_cooldown <= 0:
            self._create_bullet(15)
            self.shoot_cooldown = 0.1
            self._show_weapon()

    def _show_weapon(self):
        if self.weapon_sprite:
            self.weapon_sprite.visible = True
            offset = 35 if self.facing_right else -35
            self.weapon_sprite.center_x = self.player.center_x + offset
            self.weapon_sprite.center_y = self.player.center_y
            self.weapon_sprite.angle = 0 if self.facing_right else 180
            self.is_attacking = True
            self.attack_timer = 0

    def _create_bullet(self, speed):
        bullet = arcade.SpriteSolidColor(10, 4, arcade.color.YELLOW)
        bullet.center_x = self.player.center_x + (25 if self.facing_right else -25)
        bullet.center_y = self.player.center_y
        bullet.change_x = speed if self.facing_right else -speed
        self.bullets.append(bullet)

    def on_key_press(self, key, modifiers):
        self.keys_pressed.add(key)

        if key == arcade.key.E:
            if self.shop_open:
                self.shop_open = False
            elif self.near_shop:
                self.shop_open = True

        if self.shop_open:
            if key == arcade.key.KEY_1 and self.coins >= 20:
                self.coins -= 20
                self.current_weapon = "pistol"
                self.pistol_ammo = 30
                if self.pistol_texture:
                    self.weapon_sprite.texture = self.pistol_texture
                    self.weapon_sprite.scale = 0.35
            elif key == arcade.key.KEY_2 and self.coins >= 55:
                self.coins -= 55
                self.current_weapon = "minigun"
                if self.minigun_texture:
                    self.weapon_sprite.texture = self.minigun_texture
                    self.weapon_sprite.scale = 0.15
            elif key == arcade.key.KEY_3 and self.coins >= 50 and self.lives < 5:
                self.coins -= 50
                self.lives += 1
            elif key == arcade.key.ESCAPE:
                self.shop_open = False
            return

        if key in [arcade.key.W, arcade.key.UP, arcade.key.SPACE]:
            if self.physics_engine.can_jump():
                self.player.change_y = PLAYER_JUMP_SPEED

        if key == arcade.key.ESCAPE:
            from src.windows.main_menu_view import MainMenuView
            menu = MainMenuView()
            self.window.show_view(menu)
            menu.setup()

    def on_key_release(self, key, modifiers):
        self.keys_pressed.discard(key)

    def on_mouse_press(self, x, y, button, modifiers):
        if self.shop_open:
            return

        if button == arcade.MOUSE_BUTTON_LEFT:
            if self.current_weapon == "sword":
                if self.attack_cooldown <= 0:
                    self.is_attacking = True
                    self.attack_timer = 0
                    self.attack_cooldown = 0.4
                    try:
                        arcade.play_sound(arcade.load_sound(str(settings.AUDIO_DIR / "sword.mp3")), 0.5)
                    except:
                        pass
            else:
                self._shoot()
                if self.weapon_sprite and self.current_weapon != "sword":
                    self.weapon_sprite.visible = True
                    offset = 30 if self.facing_right else -30
                    self.weapon_sprite.center_x = self.player.center_x + offset
                    self.weapon_sprite.center_y = self.player.center_y
                    self.weapon_sprite.angle = 0 if self.facing_right else 180

    def _game_over(self):
        self.window.show_view(GameOverView2("GAME OVER", False))

    def _level_complete(self):
        game_state.coins = self.coins
        game_state.lives = self.lives
        game_state.current_weapon = self.current_weapon
        game_state.pistol_ammo = self.pistol_ammo

        from src.game.levels.platformer_level3 import PlatformerLevel3
        level3 = PlatformerLevel3(reset_state=False)
        level3.setup()
        self.window.show_view(level3)

class GameOverView2(arcade.View):
    def __init__(self, message, is_win):
        super().__init__()
        self.message = message
        self.is_win = is_win

    def on_show_view(self):
        arcade.set_background_color(arcade.color.BLACK)

    def on_draw(self):
        self.clear()

        if self.is_win:
            arcade.draw_text("ПОЗДРАВЛЯЕМ!", self.window.width // 2, self.window.height // 2 + 80,
                             arcade.color.GOLD, 52, anchor_x="center", bold=True)
            arcade.draw_text("Уровень 2 пройден!", self.window.width // 2, self.window.height // 2 + 20,
                             arcade.color.GREEN, 36, anchor_x="center")
            arcade.draw_text("Спасибо за игру!", self.window.width // 2, self.window.height // 2 - 30,
                             arcade.color.WHITE, 24, anchor_x="center")
        else:
            arcade.draw_text("GAME OVER", self.window.width // 2, self.window.height // 2 + 50,
                             arcade.color.RED, 52, anchor_x="center", bold=True)
            arcade.draw_text("Уровень 2", self.window.width // 2, self.window.height // 2,
                             arcade.color.ORANGE, 24, anchor_x="center")

        arcade.draw_text("Нажми R - Заново", self.window.width // 2, self.window.height // 2 - 80,
                         arcade.color.WHITE, 24, anchor_x="center")
        arcade.draw_text("Нажми ESC - Меню", self.window.width // 2, self.window.height // 2 - 120,
                         arcade.color.GRAY, 20, anchor_x="center")

    def on_key_press(self, key, modifiers):
        if key == arcade.key.R:
            level = PlatformerLevel2()
            self.window.show_view(level)
            level.setup()
        elif key == arcade.key.ESCAPE:
            from src.windows.main_menu_view import MainMenuView
            menu = MainMenuView()
            self.window.show_view(menu)
            menu.setup()
