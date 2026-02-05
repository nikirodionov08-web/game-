import arcade

class GameUI:
    def __init__(self, resource_manager):
        self.resource_manager = resource_manager
        self.coin_animation_frame = 0
        self.coin_animation_time = 0
        self.coin_animation_speed = 0.1

    def update(self, delta_time):
        self.coin_animation_time += delta_time
        if self.coin_animation_time >= self.coin_animation_speed:
            self.coin_animation_time = 0
            self.coin_animation_frame = (self.coin_animation_frame + 1) % 7

    def draw(self, player, window_width, window_height):
        y_pos = window_height - 30

        for i in range(player.lives):
            arcade.draw_text(
                "♥",
                20 + (i * 40), y_pos - 15,
                arcade.color.RED, 32, bold=True
            )

        arcade.draw_text(
            f"Coins: {player.coins}",
            20, y_pos - 75,
            arcade.color.YELLOW, 18, bold=True
            )

        arcade.draw_text(
            f"Weapon: {player.current_weapon}",
            20, y_pos - 110,
            arcade.color.WHITE, 14, bold=True
        )
