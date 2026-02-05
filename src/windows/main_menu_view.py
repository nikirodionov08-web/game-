import arcade
import arcade.gui
from src import settings
from src.settings import *

class MainMenuView(arcade.View):

    def __init__(self):
        super().__init__()
        self.manager = arcade.gui.UIManager()
        self.background_sprite = None
        self.music_player = None
        self.title_text = None
        self.title_shadow = None

    def setup(self):
        self.manager.enable()

        try:
            background_path = settings.IMAGES_DIR / "jungle_background.jpg"
            background = arcade.Sprite(str(background_path))
            background.center_x = self.window.width // 2
            background.center_y = self.window.height // 2
            background.width = self.window.width
            background.height = self.window.height
            self.background_sprite = arcade.SpriteList()
            self.background_sprite.append(background)
        except Exception as e:
            print(f"Не удалось загрузить фон: {e}")
            arcade.set_background_color((20, 50, 20))

        try:
            music_path = settings.AUDIO_DIR / "menu_music.mp3"
            music = arcade.load_sound(str(music_path))
            if settings.current_music_player:
                settings.current_music_player.pause()
            self.music_player = music.play(volume=settings.MUSIC_VOLUME, loop=True)
            settings.current_music_player = self.music_player
        except Exception as e:
            print(f"Не удалось загрузить музыку: {e}")

        self.title_shadow = arcade.Text(
            "ВРАТА ВРЕМЕНИ",
            self.window.width // 2 + 3,
            self.window.height - 103,
            (0, 0, 0, 200),
            font_size=60,
            anchor_x="center",
            font_name="Arial",
            bold=True
        )

        self.title_text = arcade.Text(
            "ВРАТА ВРЕМЕНИ",
            self.window.width // 2,
            self.window.height - 100,
            MENU_TITLE_COLOR,
            font_size=60,
            anchor_x="center",
            font_name="Arial",
            bold=True
        )

        center_x = self.window.width // 2
        center_y = self.window.height // 2

        v_box = arcade.gui.UIBoxLayout(space_between=MENU_BUTTON_SPACING)

        play_button = arcade.gui.UIFlatButton(text="ИГРАТЬ", width=MENU_BUTTON_WIDTH, height=MENU_BUTTON_HEIGHT)
        play_button.on_click = self.on_play_click
        v_box.add(play_button)

        settings_button = arcade.gui.UIFlatButton(text="НАСТРОЙКИ", width=MENU_BUTTON_WIDTH, height=MENU_BUTTON_HEIGHT)
        settings_button.on_click = self.on_settings_click
        v_box.add(settings_button)

        exit_button = arcade.gui.UIFlatButton(text="ВЫХОД", width=MENU_BUTTON_WIDTH, height=MENU_BUTTON_HEIGHT)
        exit_button.on_click = self.on_exit_click
        v_box.add(exit_button)

        self.manager.add(arcade.gui.UIAnchorLayout(
            anchor_x="center",
            anchor_y="center",
            children=[v_box]
        ))

    def on_show_view(self):
        arcade.set_background_color((20, 50, 20))
        self.manager.enable()

    def on_hide_view(self):
        self.manager.disable()

    def on_draw(self):
        self.clear()

        if self.background_sprite:
            self.background_sprite.draw()

        if self.title_shadow:
            self.title_shadow.draw()
        if self.title_text:
            self.title_text.draw()

        self.manager.draw()

    def on_play_click(self, event):
        from src.game.levels.platformer_level import PlatformerLevel
        level_view = PlatformerLevel()
        level_view.setup()
        self.window.show_view(level_view)

    def on_settings_click(self, event):
        from src.windows.settings_view import SettingsView
        settings_view = SettingsView(self)
        self.window.show_view(settings_view)
        settings_view.setup()

    def on_exit_click(self, event):
        arcade.exit()
