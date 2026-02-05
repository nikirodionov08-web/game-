import arcade
from src import settings
import os
from PIL import Image

class BaseWindow(arcade.Window):

    def __init__(self, width=None, height=None, title="Врата Времени", fullscreen=True):
        settings.init_native_resolution()

        if fullscreen:
            width = settings.SCREEN_WIDTH
            height = settings.SCREEN_HEIGHT
        elif width is None or height is None:
            width = 1280
            height = 720

        super().__init__(width, height, title, resizable=True, fullscreen=fullscreen)
        arcade.set_background_color(arcade.color.BLACK)

        self._setup_icon()

    def _setup_icon(self):
        try:
            icon_path = settings.IMAGES_DIR / "game_icon.png"
            portal_path = settings.IMAGES_DIR / "portal.png"

            if not icon_path.exists() and portal_path.exists():
                from PIL import Image
                portal_img = Image.open(portal_path)
                frame_w = portal_img.width // 4
                icon = portal_img.crop((0, 0, frame_w, portal_img.height))
                icon.save(icon_path)

            if icon_path.exists():
                import pyglet
                icon_img = pyglet.image.load(str(icon_path))
                self.set_icon(icon_img)
        except Exception as e:
            print(f"Иконка не установлена: {e}")

    def setup(self):
        pass
