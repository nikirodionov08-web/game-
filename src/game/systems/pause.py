import arcade
import arcade.gui

class PauseOverlay:

    def __init__(self, game_view):
        self.game_view = game_view
        self.manager = arcade.gui.UIManager()
        self.is_paused = False

        self.background_color = (0, 0, 0, 180)

        self._setup_ui()

    def _setup_ui(self):
        v_box = arcade.gui.UIBoxLayout(space_between=20)

        resume_button = arcade.gui.UIFlatButton(
            text="ПРОДОЛЖИТЬ",
            width=300,
            height=60
        )
        resume_button.on_click = self._on_resume
        v_box.add(resume_button)

        settings_button = arcade.gui.UIFlatButton(
            text="НАСТРОЙКИ",
            width=300,
            height=60
        )
        settings_button.on_click = self._on_settings
        v_box.add(settings_button)

        menu_button = arcade.gui.UIFlatButton(
            text="ГЛАВНОЕ МЕНЮ",
            width=300,
            height=60
        )
        menu_button.on_click = self._on_main_menu
        v_box.add(menu_button)

        self.manager.add(
            arcade.gui.UIAnchorLayout(
                anchor_x="center",
                anchor_y="center",
                children=[v_box]
            )
        )

    def toggle_pause(self):
        self.is_paused = not self.is_paused
        if self.is_paused:
            self.manager.enable()
        else:
            self.manager.disable()

    def draw(self, window_width, window_height):
        if not self.is_paused:
            return

        arcade.draw_lrtb_rectangle_filled(
            0, window_width, window_height, 0,
            self.background_color
        )

        arcade.draw_text(
            "ПАУЗА",
            window_width / 2,
            window_height - 100,
            arcade.color.WHITE,
            font_size=60,
            anchor_x="center",
            bold=True
        )

        self.manager.draw()

    def _on_resume(self, event):
        self.toggle_pause()

    def _on_settings(self, event):
        from src.windows.settings_view import SettingsView
        self.manager.disable()
        settings_view = SettingsView(self.game_view)
        self.game_view.window.show_view(settings_view)
        settings_view.setup()

    def _on_main_menu(self, event):
        from src.windows.main_menu_view import MainMenuView
        self.manager.disable()
        menu_view = MainMenuView()
        self.game_view.window.show_view(menu_view)
        menu_view.setup()
