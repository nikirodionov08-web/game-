import arcade
from src import settings
import random
from PIL import Image
import io

TILE_SIZE = 32
PLAYER_SCALE = 0.7
GRAVITY = 1.0
PLAYER_JUMP_SPEED = 16
PLAYER_MOVE_SPEED = 5

class GameState:
    def __init__(self):
        self.coins = 0
        self.lives = 3
        self.current_weapon = "sword"
        self.pistol_ammo = 0

    def reset(self):
        self.coins = 0
        self.lives = 3
        self.current_weapon = "sword"
        self.pistol_ammo = 0

game_state = GameState()

def crop_transparent(texture, margin=2, threshold=250):
    try:
        img = texture.image
        if img.mode != 'RGBA':
            img = img.convert('RGBA')

        datas = img.getdata()
        new_data = []
        for item in datas:
            if item[0] >= threshold and item[1] >= threshold and item[2] >= threshold:
                new_data.append((255, 255, 255, 0))
            else:
                new_data.append(item)
        img.putdata(new_data)

        bbox = img.getbbox()
        if bbox:
            x1, y1, x2, y2 = bbox
            x1 = max(0, x1 - margin)
            y1 = max(0, y1 - margin)
            x2 = min(img.width, x2 + margin)
            y2 = min(img.height, y2 + margin)

            cropped = img.crop((x1, y1, x2, y2))
            tex_name = f"cropped_{random.randint(0, 1000000)}"
            return arcade.Texture(tex_name, cropped)
    except:
        pass
    return texture

class GameOverView(arcade.View):
    def __init__(self, text, won=False):
        super().__init__()
        self.text = text
        self.won = won
        self.manager = arcade.gui.UIManager()

    def setup(self):
        self.manager.enable()
        v_box = arcade.gui.UIBoxLayout()

        label = arcade.gui.UILabel(text=self.text, font_size=40, font_name="Arial", text_color=arcade.color.WHITE)
        v_box.add(label)

        btn = arcade.gui.UIFlatButton(text="В МЕНЮ", width=200)
        btn.on_click = self.on_menu_click
        v_box.add(btn)

        self.manager.add(arcade.gui.UIAnchorLayout(anchor_x="center", anchor_y="center", children=[v_box]))

    def on_show_view(self):
        arcade.set_background_color(arcade.color.BLACK)
        self.setup()

    def on_draw(self):
        self.clear()
        self.manager.draw()

    def on_menu_click(self, event):
        from src.windows.main_menu_view import MainMenuView
        menu = MainMenuView()
        self.window.show_view(menu)
        menu.setup()

class PlatformerLevel(arcade.View):
    def __init__(self, reset_state=True):
        super().__init__()

        if reset_state:
            game_state.reset()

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
        self.boss_texture = None
        self.shop_texture = None
        self.background_texture = None
        self.background_sprite_fixed = None
        self.pistol_texture = None
        self.minigun_texture = None
        self.heart_texture = None

        self.weapon_sprite = None

        self.level_width = 3000
        self.level_height = 1200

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

        bg_path = img / "backraung.png"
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
        self.player.center_y = 200
        self.scene.add_sprite("Player", self.player)

        if self.sword_texture:
            self.sword_sprite = arcade.Sprite()
            self.sword_sprite.texture = self.sword_texture
            self.sword_sprite.scale = 0.12
            self.sword_sprite.visible = False
            self.scene.add_sprite("Sword", self.sword_sprite)

        self.weapon_sprite = arcade.Sprite()
        if self.pistol_texture:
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
            (150, 150, 4),
            (400, 150, 4),
            (650, 150, 4),

            (250, 260, 5),
            (550, 260, 5),

            (100, 370, 4),
            (400, 370, 5),
            (700, 370, 4),

            (200, 480, 6),
            (550, 480, 5),

            (50, 590, 4),
            (350, 590, 5),
            (650, 590, 4),

            (150, 700, 5),
            (500, 700, 5),

            (300, 810, 6),

            (1000, 150, 4),
            (1250, 150, 4),
            (1500, 150, 4),

            (1100, 260, 5),
            (1400, 260, 5),

            (950, 370, 4),
            (1250, 370, 5),
            (1550, 370, 4),

            (1050, 480, 6),
            (1400, 480, 5),

            (900, 590, 4),
            (1200, 590, 5),
            (1500, 590, 4),

            (1000, 700, 5),
            (1350, 700, 5),

            (1150, 810, 6),

            (1800, 150, 8),
            (1850, 200, 8),
            (1900, 250, 8),
            (1950, 300, 8),
            (2000, 350, 8),
            (2050, 400, 8),
            (2100, 450, 8),
            (2150, 500, 8),
            (2200, 550, 8),
            (2250, 600, 8),
            (2300, 650, 8),
            (2350, 700, 8),
            (2400, 750, 8),
            (2450, 800, 8),
            (2500, 850, 12),
        ]

        for px, py, width in platforms:
            for i in range(width):
                self._add_block(px + i * TILE_SIZE + TILE_SIZE//2, py, is_grass=True)

        coin_positions = [
            (180, 210), (210, 210), (430, 210), (460, 210), (680, 210),
            (280, 320), (310, 320), (580, 320), (610, 320),
            (130, 430), (430, 430), (460, 430), (730, 430),
            (230, 540), (260, 540), (580, 540), (610, 540),
            (80, 650), (380, 650), (410, 650), (680, 650),
            (180, 760), (530, 760), (560, 760),
            (330, 870), (360, 870), (390, 870),

            (1030, 210), (1280, 210), (1530, 210),
            (1130, 320), (1160, 320), (1430, 320),
            (980, 430), (1280, 430), (1580, 430),
            (1080, 540), (1430, 540), (1460, 540),
            (930, 650), (1230, 650), (1530, 650),
            (1030, 760), (1380, 760),
            (1180, 870), (1210, 870), (1240, 870),

            (1830, 210), (1880, 260), (1930, 310),
            (1980, 360), (2030, 410), (2080, 460),
            (2130, 510), (2180, 560), (2230, 610),
            (2280, 660), (2330, 710), (2380, 760),
            (2530, 910), (2580, 910), (2630, 910),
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
            (450, 210), (700, 210),
            (300, 320), (600, 320),
            (450, 430), (750, 430),
            (280, 540), (600, 540),
            (400, 650), (700, 650),
            (200, 760), (550, 760),

            (1050, 210), (1300, 210), (1550, 210),
            (1150, 320), (1450, 320),
            (1000, 430), (1300, 430), (1600, 430),
            (1100, 540), (1450, 540),
            (950, 650), (1250, 650), (1550, 650),
            (1050, 760), (1400, 760),
        ]

        self.total_mobs = len(mob_positions)

        for idx, (ex, ey) in enumerate(mob_positions):
            if self.mob_texture:
                enemy = arcade.Sprite()
                enemy.texture = self.mob_texture
                enemy.scale = 0.18
                enemy.center_x = ex
                enemy.center_y = ey
                initial_direction = 1 if idx % 2 == 0 else -1
                enemy.properties = {"direction": initial_direction, "speed": 1.0, "start_x": ex, "health": 1}
                self.scene.add_sprite("Enemies", enemy)

    def _spawn_boss(self):
        if self.boss_texture and not self.boss_spawned:
            self.boss_spawned = True
            self.boss_sprite = arcade.Sprite()
            self.boss_sprite.texture = self.boss_texture
            self.boss_sprite.scale = 0.3
            self.boss_sprite.center_x = 2700
            self.boss_sprite.center_y = 930
            self.boss_sprite.properties = {"health": 3, "direction": 1, "speed": 1.0, "start_x": 2700, "aggressive": False}
            self.scene.add_sprite("Boss", self.boss_sprite)

            for i in range(8):
                self._add_block(2200 + i * TILE_SIZE + TILE_SIZE//2, 950, is_grass=True)
            for i in range(6):
                self._add_block(2250 + i * TILE_SIZE + TILE_SIZE//2, 1050, is_grass=True)
            for i in range(5):
                self._add_block(2950 + i * TILE_SIZE + TILE_SIZE//2, 950, is_grass=True)

    def _spawn_portal(self):
        if not self.portal_spawned and self.boss_killed:
            self.portal_spawned = True
            portal = arcade.Sprite()
            if self.portal_textures:
                portal.texture = self.portal_textures[0]
                portal.scale = 0.4
            else:
                portal = arcade.SpriteSolidColor(50, 80, arcade.color.PURPLE)
            portal.center_x = 2800
            portal.center_y = 930
            self.scene.add_sprite("Portal", portal)

    def on_show_view(self):
        arcade.set_background_color((140, 100, 60))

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

        for i in range(self.lives):
            arcade.draw_text("♥", 20 + i * 35, self.window.height - 40, arcade.color.RED, 28, bold=True)

        arcade.draw_text(f"Coins: {self.coins}", 20, self.window.height - 75, arcade.color.GOLD, 18, bold=True)

        weapon_name = {"sword": "Меч", "pistol": "Пистолет", "minigun": "Миниган"}.get(self.current_weapon, self.current_weapon)
        arcade.draw_text(f"[{weapon_name}]", 20, self.window.height - 100, arcade.color.WHITE, 14)

        if self.current_weapon == "pistol":
            arcade.draw_text(f"Патроны: {self.pistol_ammo}/30", 20, self.window.height - 120, arcade.color.LIGHT_GRAY, 12)
        elif self.current_weapon == "minigun":
            arcade.draw_text("Патроны: ∞", 20, self.window.height - 120, arcade.color.LIGHT_GRAY, 12)

        mobs_left = self.total_mobs - self.mobs_killed
        if not self.boss_spawned:
            arcade.draw_text(f"Мобы: {mobs_left}/{self.total_mobs}", self.window.width - 150, self.window.height - 40, arcade.color.WHITE, 16)
        elif self.boss_sprite and not self.boss_killed:
            boss_hp = self.boss_sprite.properties["health"]
            arcade.draw_text(f"БОСС: {boss_hp}/3", self.window.width - 150, self.window.height - 40, arcade.color.ORANGE, 16, bold=True)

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
                            self.coins += 5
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
                            self.coins += 20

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
                    self.coins += 5
                    self.mobs_killed += 1
                break

            if self.boss_sprite and not self.boss_killed:
                if arcade.check_for_collision(bullet, self.boss_sprite):
                    bullet.remove_from_sprite_lists()
                    self.boss_sprite.properties["health"] -= 1
                    if self.boss_sprite.properties["health"] <= 0:
                        self.boss_sprite.remove_from_sprite_lists()
                        self.boss_killed = True
                        self.coins += 20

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

            player_on_boss_platform = self.player.center_y > 800 and self.player.center_x > 2400

            if player_on_boss_platform:
                props["aggressive"] = True
                if self.player.center_x < self.boss_sprite.center_x:
                    self.boss_sprite.center_x -= props["speed"]
                    self.boss_sprite.texture = self.boss_texture.flip_horizontally()
                else:
                    self.boss_sprite.center_x += props["speed"]
                    self.boss_sprite.texture = self.boss_texture

                self.boss_sprite.center_x = max(2420, min(2900, self.boss_sprite.center_x))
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
            shoot_interval = 1.5 if player_on_boss_platform else 2.5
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
               enemy.center_x > props["start_x"] + 80 or \
               enemy.center_x < props["start_x"] - 80:
                props["direction"] *= -1

            if props["direction"] < 0:
                enemy.texture = self.mob_texture.flip_horizontally()
            else:
                enemy.texture = self.mob_texture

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
        speed = 4

        bullet = arcade.SpriteSolidColor(15, 8, arcade.color.ORANGE_RED)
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
        self.window.show_view(GameOverView("GAME OVER", False))

    def _level_complete(self):
        game_state.coins = self.coins
        game_state.lives = self.lives
        game_state.current_weapon = self.current_weapon
        game_state.pistol_ammo = self.pistol_ammo

        from src.game.levels.platformer_level2 import PlatformerLevel2
        level2 = PlatformerLevel2(reset_state=False)
        level2.setup()
        self.window.show_view(level2)

