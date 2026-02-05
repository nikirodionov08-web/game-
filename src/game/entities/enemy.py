import arcade
import random

class Enemy(arcade.Sprite):

    def __init__(self, x, y, enemy_type="patrol"):
        super().__init__()

        self.idle_texture = arcade.load_texture(
            ":resources:/images/animated_characters/zombie/zombie_idle.png"
        )
        self.walk_textures = [
            arcade.load_texture(f":resources:/images/animated_characters/zombie/zombie_walk{i}.png")
            for i in range(8)
        ]
        self.texture = self.idle_texture

        self.center_x = x
        self.center_y = y
        self.scale = 1.0

        self.health = 50
        self.max_health = 50
        self.damage = 10
        self.speed = 2
        self.enemy_type = enemy_type

        self.current_texture = 0
        self.texture_change_time = 0
        self.texture_change_delay = 0.15

        self.hit_flash_time = 0
        self.is_hit = False

        self.patrol_direction = random.choice([-1, 1])
        self.patrol_distance = 200
        self.start_x = x
        self.aggro_range = 400
        self.attack_range = 50

        self.direction_change_timer = 0
        self.direction_change_interval = random.uniform(2.0, 5.0)

        self.can_shoot = True
        self.shoot_cooldown = 0
        self.shoot_cooldown_time = 2.0

    def update(self, delta_time, player_x, player_y):
        distance_to_player = ((self.center_x - player_x) ** 2 + (self.center_y - player_y) ** 2) ** 0.5

        if self.enemy_type == "patrol":
            self._patrol_behavior(delta_time)
        elif self.enemy_type == "chaser":
            self._chase_behavior(delta_time, player_x, distance_to_player)

        if not self.can_shoot:
            self.shoot_cooldown += delta_time
            if self.shoot_cooldown >= self.shoot_cooldown_time:
                self.can_shoot = True
                self.shoot_cooldown = 0

        self.texture_change_time += delta_time
        if self.texture_change_time >= self.texture_change_delay:
            self.texture_change_time = 0
            self.current_texture = (self.current_texture + 1) % len(self.walk_textures)
            base_tex = self.walk_textures[self.current_texture]

            direction = 0
            if self.enemy_type == "patrol":
                direction = self.patrol_direction
            elif self.enemy_type == "chaser":
                if player_x > self.center_x: direction = 1
                elif player_x < self.center_x: direction = -1

            if direction < 0:
                self.texture = base_tex.flip_horizontally()
            else:
                self.texture = base_tex

        if self.is_hit:
            self.hit_flash_time += delta_time
            if self.hit_flash_time >= 0.1:
                self.is_hit = False
                self.hit_flash_time = 0
                self.alpha = 255

        return distance_to_player < self.attack_range and self.can_shoot

    def _patrol_behavior(self, delta_time):
        self.direction_change_timer += delta_time

        if self.direction_change_timer >= self.direction_change_interval:
            self.patrol_direction = random.choice([-1, 1])
            self.direction_change_timer = 0
            self.direction_change_interval = random.uniform(2.0, 5.0)

        self.center_x += self.patrol_direction * self.speed

        if abs(self.center_x - self.start_x) > self.patrol_distance:
            self.patrol_direction *= -1
            self.direction_change_timer = 0

    def _chase_behavior(self, delta_time, player_x, distance_to_player):
        if distance_to_player < self.aggro_range:
            if player_x > self.center_x:
                self.center_x += self.speed
            elif player_x < self.center_x:
                self.center_x -= self.speed

    def shoot(self):
        if self.can_shoot:
            self.can_shoot = False
            return True
        return False

    def take_damage(self, damage):
        self.health -= damage
        self.is_hit = True
        self.alpha = 100
        return self.health <= 0
