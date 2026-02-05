import arcade
from src import settings

class ResourceManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self.tiles = {}
        self.player_sprites = {}
        self.enemy_sprites = {}
        self.boss_sprites = {}
        self.decorations = {}
        self.ui_sprites = {}
        self.objects = {}

        self._initialized = True

    def load_all(self):
        self._load_tiles()
        self._load_player()
        self._load_enemies()
        self._load_decorations()
        self._load_ui()
        self._load_objects()
        self._load_backgrounds()

    def _load_tiles(self):
        tileset_path = settings.IMAGES_DIR / "tiles.png"
        if not tileset_path.exists():
            return

        tile_size = 16
        tileset_width = 24
        tileset_height = 11

        full_texture = arcade.load_texture(str(tileset_path))

        for y in range(tileset_height):
            for x in range(tileset_width):
                key = f"tile_{x}_{y}"
                self.tiles[key] = full_texture.crop(
                    x * tile_size,
                    y * tile_size,
                    tile_size,
                    tile_size
                )

    def _load_player(self):
        player_files = [
            ("player1.png", "idle"),
            ("player2.png", "walk"),
            ("player3.png", "jump"),
            ("player4.png", "attack")
        ]
        for file, name in player_files:
            path = settings.IMAGES_DIR / file
            if path.exists():
                self.player_sprites[name] = arcade.load_texture(str(path))

    def _load_enemies(self):
        mobs_path = settings.IMAGES_DIR / "mobs and boss.png"
        mob_path = settings.IMAGES_DIR / "mob.png"
        mob2_path = settings.IMAGES_DIR / "mob2.png"
        boss_path = settings.IMAGES_DIR / "boss.png"

        if mob_path.exists():
            self.enemy_sprites["normal"] = arcade.load_texture(str(mob_path))

        if mob2_path.exists():
            self.enemy_sprites["mob2"] = arcade.load_texture(str(mob2_path))

        if boss_path.exists():
            self.boss_sprites["boss"] = arcade.load_texture(str(boss_path))

        if mobs_path.exists():
            full_texture = arcade.load_texture(str(mobs_path))
            if "normal" not in self.enemy_sprites:
                self.enemy_sprites["normal"] = full_texture.crop(0, 0, 128, 128)
            if "boss" not in self.boss_sprites:
                self.boss_sprites["boss"] = full_texture.crop(128, 0, 128, 128)

    def _load_decorations(self):
        trees_path = settings.IMAGES_DIR / "trees.png"
        stones_path = settings.IMAGES_DIR / "snone.png"

        if trees_path.exists():
            tree_texture = arcade.load_texture(str(trees_path))
            for i in range(6):
                self.decorations[f"tree_{i}"] = tree_texture

        if stones_path.exists():
            stone_texture = arcade.load_texture(str(stones_path))
            for i in range(9):
                self.decorations[f"stone_{i}"] = stone_texture

    def _load_ui(self):
        heart_path = settings.IMAGES_DIR / "heart.png"
        coins_path = settings.IMAGES_DIR / "coins.png"

        if heart_path.exists():
            self.ui_sprites["heart"] = arcade.load_texture(str(heart_path))

        if coins_path.exists():
            coin_texture = arcade.load_texture(str(coins_path))
            coin_width = 64
            for i in range(7):
                self.ui_sprites[f"coin_{i}"] = coin_texture.crop(
                    i * coin_width, 0, coin_width, 64
                )

    def _load_objects(self):
        portal_path = settings.IMAGES_DIR / "portal.png"
        shop_path = settings.IMAGES_DIR / "shop.png"
        sword_path = settings.IMAGES_DIR / "sword.png"
        water_path = settings.IMAGES_DIR / "water.png"
        checkpoint_path = settings.IMAGES_DIR / "checkpoint.png"
        pistol_path = settings.IMAGES_DIR / "pistol.png"
        minigun_path = settings.IMAGES_DIR / "minigun.png"

        if portal_path.exists():
            portal_texture = arcade.load_texture(str(portal_path))
            portal_width = 64
            for i in range(4):
                self.objects[f"portal_{i}"] = portal_texture.crop(
                    i * portal_width, 0, portal_width, 64
                )

        if shop_path.exists():
            self.objects["shop"] = arcade.load_texture(str(shop_path))

        if sword_path.exists():
            self.objects["sword"] = arcade.load_texture(str(sword_path))

        if water_path.exists():
            self.objects["water"] = arcade.load_texture(str(water_path))

        if checkpoint_path.exists():
            self.objects["checkpoint"] = arcade.load_texture(str(checkpoint_path))

        if pistol_path.exists():
            self.objects["pistol"] = arcade.load_texture(str(pistol_path))

        if minigun_path.exists():
            self.objects["minigun"] = arcade.load_texture(str(minigun_path))

    def _load_backgrounds(self):
        bg1_path = settings.IMAGES_DIR / "backraung.png"
        bg2_path = settings.IMAGES_DIR / "backgraund2.png"
        bg3_path = settings.IMAGES_DIR / "background3.webp"
        menu_bg_path = settings.IMAGES_DIR / "menu_background.png"

        if bg1_path.exists():
            self.objects["background1"] = arcade.load_texture(str(bg1_path))

        if bg2_path.exists():
            self.objects["background2"] = arcade.load_texture(str(bg2_path))

        if bg3_path.exists():
            self.objects["background3"] = arcade.load_texture(str(bg3_path))

        if menu_bg_path.exists():
            self.objects["menu_background"] = arcade.load_texture(str(menu_bg_path))

    def get_tile(self, x, y):
        key = f"tile_{x}_{y}"
        return self.tiles.get(key)

    def get_coin_frame(self, frame):
        return self.ui_sprites.get(f"coin_{frame % 7}")

    def get_portal_frame(self, frame):
        return self.objects.get(f"portal_{frame % 4}")
