import arcade
import arcade.gui
from src import settings
from src.settings import *

class SettingsView(arcade.View):

    def __init__(self, previous_view):
        super().__init__()
        self.previous_view = previous_view
        self.manager = arcade.gui.UIManager()
        self.volume_label = None
        self.fps_label = None
        self.resolution_label = None
        self.resolution_dropdown = None

    def setup(self):
        self.manager.enable()

        v_box = arcade.gui.UIBoxLayout(space_between=15, vertical=True, align="center")

        title_label = arcade.gui.UILabel(
            text="НАСТРОЙКИ",
            font_size=40,
            font_name="Arial",
            text_color=MENU_TITLE_COLOR,
            bold=True
        )
        v_box.add(title_label)

        v_box.add(arcade.gui.UISpace(height=20))

        audio_label = arcade.gui.UILabel(
            text="АУДИО",
            font_size=24,
            font_name="Arial",
            text_color=(100, 200, 255),
            bold=True
        )
        v_box.add(audio_label)

        volume_box = arcade.gui.UIBoxLayout(space_between=10, vertical=False)

        self.volume_label = arcade.gui.UILabel(
            text=f"Громкость музыки: {int(settings.MUSIC_VOLUME * 100)}%",
            font_size=18,
            font_name="Arial",
            text_color=arcade.color.WHITE,
            width=300
        )
        volume_box.add(self.volume_label)

        v_box.add(volume_box)

        volume_buttons_box = arcade.gui.UIBoxLayout(space_between=10, vertical=False)

        minus_button = arcade.gui.UIFlatButton(text="-", width=50, height=40)
        minus_button.on_click = self.decrease_volume
        volume_buttons_box.add(minus_button)

        plus_button = arcade.gui.UIFlatButton(text="+", width=50, height=40)
        plus_button.on_click = self.increase_volume
        volume_buttons_box.add(plus_button)

        mute_button = arcade.gui.UIFlatButton(text="Выкл", width=70, height=40)
        mute_button.on_click = self.mute_volume
        volume_buttons_box.add(mute_button)

        max_button = arcade.gui.UIFlatButton(text="Макс", width=70, height=40)
        max_button.on_click = self.max_volume
        volume_buttons_box.add(max_button)

        v_box.add(volume_buttons_box)

        v_box.add(arcade.gui.UISpace(height=20))

        graphics_label = arcade.gui.UILabel(
            text="ГРАФИКА",
            font_size=24,
            font_name="Arial",
            text_color=(100, 200, 255),
            bold=True
        )
        v_box.add(graphics_label)

        self.fps_label = arcade.gui.UILabel(
            text=f"FPS: {FPS}",
            font_size=18,
            font_name="Arial",
            text_color=arcade.color.WHITE
        )
        v_box.add(self.fps_label)

        v_box.add(arcade.gui.UISpace(height=10))

        self.resolution_label = arcade.gui.UILabel(
            text="Разрешение:",
            font_size=18,
            font_name="Arial",
            text_color=arcade.color.WHITE
        )
        v_box.add(self.resolution_label)

        fullscreen_button = arcade.gui.UIFlatButton(
            text="Режим: " + ("ПОЛНЫЙ ЭКРАН" if self.window.fullscreen else "ОКОННЫЙ"),
            width=290,
            height=40
        )
        fullscreen_button.on_click = lambda e: self.toggle_fullscreen(fullscreen_button)
        v_box.add(fullscreen_button)

        v_box.add(arcade.gui.UISpace(height=10))

        resolution_grid = arcade.gui.UIGridLayout(
            column_count=2,
            row_count=2,
            horizontal_spacing=10,
            vertical_spacing=10
        )

        res_720p = arcade.gui.UIFlatButton(
            text="1280x720",
            width=140,
            height=40
        )
        res_720p.on_click = lambda e: self.set_resolution(1280, 720)
        resolution_grid.add(res_720p, 0, 0)

        res_900p = arcade.gui.UIFlatButton(
            text="1600x900",
            width=140,
            height=40
        )
        res_900p.on_click = lambda e: self.set_resolution(1600, 900)
        resolution_grid.add(res_900p, 0, 1)

        res_1080p = arcade.gui.UIFlatButton(
            text="1920x1080",
            width=140,
            height=40
        )
        res_1080p.on_click = lambda e: self.set_resolution(1920, 1080)
        resolution_grid.add(res_1080p, 1, 0)

        res_1440p = arcade.gui.UIFlatButton(
            text="2560x1440",
            width=140,
            height=40
        )
        res_1440p.on_click = lambda e: self.set_resolution(2560, 1440)
        resolution_grid.add(res_1440p, 1, 1)

        v_box.add(resolution_grid)

        back_button = arcade.gui.UIFlatButton(
            text="НАЗАД",
            width=MENU_BUTTON_WIDTH,
            height=MENU_BUTTON_HEIGHT
        )
        back_button.on_click = self.on_back_click
        v_box.add(back_button)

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
        self.manager.draw()

    def on_back_click(self, event):
        self.window.show_view(self.previous_view)

    def decrease_volume(self, event):
        settings.MUSIC_VOLUME = max(0.0, settings.MUSIC_VOLUME - 0.1)
        self.update_volume()

    def increase_volume(self, event):
        settings.MUSIC_VOLUME = min(1.0, settings.MUSIC_VOLUME + 0.1)
        self.update_volume()

    def mute_volume(self, event):
        settings.MUSIC_VOLUME = 0.0
        self.update_volume()

    def max_volume(self, event):
        settings.MUSIC_VOLUME = 1.0
        self.update_volume()

    def update_volume(self):
        if self.volume_label:
            self.volume_label.text = f"Громкость музыки: {int(settings.MUSIC_VOLUME * 100)}%"

        if settings.current_music_player:
            settings.current_music_player.volume = settings.MUSIC_VOLUME

    def toggle_fullscreen(self, button):
        self.window.set_fullscreen(not self.window.fullscreen)
        button.text = "Режим: " + ("ПОЛНЫЙ ЭКРАН" if self.window.fullscreen else "ОКОННЫЙ")

        if not self.window.fullscreen:
            self.window.set_size(1280, 720)
            self.window.center_window()
            if self.resolution_label:
                self.resolution_label.text = "Разрешение: 1280x720"

    def set_native_resolution(self):
        settings.init_native_resolution()
        self.set_resolution(settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)

    def set_resolution(self, width, height):
        settings.set_resolution(width, height)

        if not self.window.fullscreen:
            self.window.set_size(width, height)
            self.window.center_window()

        if self.resolution_label:
            self.resolution_label.text = f"Разрешение: {width}x{height}"

    def change_resolution(self, event):
        width, height = settings.get_next_resolution()
        self.set_resolution(width, height)
