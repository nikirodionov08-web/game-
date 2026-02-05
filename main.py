import arcade
from src.windows.base_window import BaseWindow
from src.windows.main_menu_view import MainMenuView

if __name__ == "__main__":
    window = BaseWindow()
    window.ctx.default_texture_filter = (window.ctx.LINEAR, window.ctx.LINEAR)

    menu_view = MainMenuView()
    window.show_view(menu_view)
    menu_view.setup()

    arcade.run()
