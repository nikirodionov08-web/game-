import arcade
import math

class Bullet(arcade.Sprite):

    def __init__(self, start_x, start_y, target_x, target_y, speed=800, damage=10, is_player_bullet=True):
        super().__init__()
        self.texture = arcade.load_texture(
            ":resources:/images/space_shooter/laserBlue01.png"
        )
        self.center_x = start_x
        self.center_y = start_y
        self.speed = speed
        self.damage = damage
        self.is_player_bullet = is_player_bullet

        x_diff = target_x - start_x
        y_diff = target_y - start_y
        angle = math.atan2(y_diff, x_diff)

        self.change_x = math.cos(angle) * speed
        self.change_y = math.sin(angle) * speed
        self.angle = math.degrees(-angle)

        self.lifetime = 0
        self.max_lifetime = 5.0

    def update(self, delta_time):
        self.lifetime += delta_time

        if (
            self.center_x < -500
            or self.center_x > 10000
            or self.center_y < -500
            or self.center_y > 2000
            or self.lifetime > self.max_lifetime
        ):
            self.remove_from_sprite_lists()

        self.center_x += self.change_x * delta_time
        self.center_y += self.change_y * delta_time
