import arcade
import arcade.gui
from src.settings import *

class StartView(arcade.View):

    def __init__(self):
        super().__init__()
        self.manager = arcade.gui.UIManager()

    def setup(self):
        self.manager.enable()

        back_button = arcade.gui.UIFlatButton(
            text="НАЗАД В МЕНЮ",
            width=MENU_BUTTON_WIDTH,
            height=MENU_BUTTON_HEIGHT
        )
        back_button.on_click = self.on_back_click

        self.manager.add(arcade.gui.UIAnchorLayout(
            anchor_x="center",
            anchor_y="bottom",
            align_y=50,
            children=[back_button]
        ))

    def on_show_view(self):
        arcade.set_background_color(arcade.color.BLACK)
        self.manager.enable()

    def on_hide_view(self):
        self.manager.disable()

    def on_draw(self):
        self.clear()

        arcade.draw_text(
            "ВЫБОР УРОВНЯ",
            self.window.width // 2,
            self.window.height // 2 + 100,
            arcade.color.WHITE,
            font_size=40,
            anchor_x="center",
            font_name="Arial",
            bold=True
        )

        arcade.draw_text(
            "Скоро появится...",
            self.window.width // 2,
            self.window.height // 2,
            arcade.color.GRAY,
            font_size=30,
            anchor_x="center",
            font_name="Arial"
        )

        self.manager.draw()

    def on_back_click(self, event):
        from src.windows.main_menu_view import MainMenuView
        menu_view = MainMenuView()
        self.window.show_view(menu_view)
        menu_view.setup()
