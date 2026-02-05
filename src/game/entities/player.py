import arcade
import enum

class FaceDirection(enum.Enum):
    LEFT = 0
    RIGHT = 1

class Player(arcade.Sprite):

    def __init__(self):
        super().__init__()
        self.scale = 2.0
        self.speed = 3
        self.lives = 3
        self.max_health = 1
        self.health = 1
        self.jump_speed = 15
        self.coins = 0
        self.current_weapon = "sword"
        self.attack_damage = 1

        self.idle_texture = None
        self.walk_textures = []
        self.textures_loaded = False

        self.weapon_texture = None
        self.pistol_texture = None
        self.minigun_texture = None
        self.sword_texture = None

        self.current_texture = 0
        self.texture_change_time = 0
        self.texture_change_delay = 0.1

        self.is_walking = False
        self.face_direction = FaceDirection.RIGHT
        self.can_attack = True
        self.attack_cooldown = 0
        self.attack_cooldown_time = 0.5
        self.is_attacking = False
        self.attack_time = 0
        self.attack_duration = 0.3

        self.change_x = 0
        self.change_y = 0

        self.hit_flash_time = 0
        self.is_hit = False
        self.invulnerable_time = 0
        self.is_invulnerable = False

    def load_textures(self, resource_manager):
        if resource_manager.player_sprites.get("idle"):
            self.idle_texture = resource_manager.player_sprites["idle"]
            self.texture = self.idle_texture
            self.walk_textures = [
                resource_manager.player_sprites.get("walk", self.idle_texture),
                resource_manager.player_sprites.get("jump", self.idle_texture),
            ]
            self.textures_loaded = True
        else:
            self.idle_texture = arcade.load_texture(
                ":resources:/images/animated_characters/male_person/malePerson_idle.png"
            )
            self.texture = self.idle_texture
            self.walk_textures = [
                arcade.load_texture(
                    f":resources:/images/animated_characters/male_person/malePerson_walk{i}.png"
                )
                for i in range(8)
            ]
            self.textures_loaded = True

        self.pistol_texture = resource_manager.objects.get("pistol")
        self.minigun_texture = resource_manager.objects.get("minigun")
        self.sword_texture = resource_manager.objects.get("sword")
        self._update_weapon_texture()

    def update_animation(self, delta_time: float = 1 / 60):
        if self.is_walking:
            self.texture_change_time += delta_time
            if self.texture_change_time >= self.texture_change_delay:
                self.texture_change_time = 0
                self.current_texture = (self.current_texture + 1) % len(self.walk_textures)

            if self.face_direction == FaceDirection.RIGHT:
                self.texture = self.walk_textures[self.current_texture]
            else:
                self.texture = self.walk_textures[self.current_texture].flip_horizontally()
        else:
            if self.face_direction == FaceDirection.RIGHT:
                self.texture = self.idle_texture
            else:
                self.texture = self.idle_texture.flip_horizontally()

    def update(self, delta_time, keys_pressed):
        self.change_x = 0

        if arcade.key.LEFT in keys_pressed or arcade.key.A in keys_pressed:
            self.change_x = -self.speed
        if arcade.key.RIGHT in keys_pressed or arcade.key.D in keys_pressed:
            self.change_x = self.speed

        if self.change_x < 0:
            self.face_direction = FaceDirection.LEFT
        elif self.change_x > 0:
            self.face_direction = FaceDirection.RIGHT

        self.is_walking = self.change_x != 0

        if not self.can_attack:
            self.attack_cooldown += delta_time
            if self.attack_cooldown >= self.attack_cooldown_time:
                self.can_attack = True
                self.attack_cooldown = 0

        if self.is_attacking:
            self.attack_time += delta_time
            if self.attack_time >= self.attack_duration:
                self.is_attacking = False
                self.attack_time = 0

        if self.is_invulnerable:
            self.invulnerable_time += delta_time
            if int(self.invulnerable_time * 10) % 2 == 0:
                self.alpha = 100
            else:
                self.alpha = 255

            if self.invulnerable_time >= 1.5:
                self.is_invulnerable = False
                self.invulnerable_time = 0
                self.alpha = 255

    def attack(self):
        if self.can_attack:
            self.can_attack = False
            self.is_attacking = True
            self.attack_time = 0
            return True
        return False

    def shoot(self):
        return self.attack()

    def add_coins(self, amount):
        self.coins += amount

    def spend_coins(self, amount):
        if self.coins >= amount:
            self.coins -= amount
            return True
        return False

    def take_damage(self, damage=1):
        if self.is_invulnerable:
            return False

        self.lives -= damage
        self.is_invulnerable = True
        self.invulnerable_time = 0

        if self.lives <= 0:
            self.lives = 0
            return True
        return False

    def heal(self, amount=1):
        self.lives = min(self.lives + amount, 3)

    def set_weapon(self, weapon_name):
        self.current_weapon = weapon_name
        self._update_weapon_texture()

    def _update_weapon_texture(self):
        if self.current_weapon == "pistol":
            self.weapon_texture = self.pistol_texture
        elif self.current_weapon == "minigun":
            self.weapon_texture = self.minigun_texture
        elif self.current_weapon == "sword":
            self.weapon_texture = self.sword_texture
        else:
            self.weapon_texture = None

    def draw_weapon(self):
        if self.weapon_texture and self.current_weapon != "sword":
            weapon_sprite = arcade.Sprite()
            weapon_sprite.texture = self.weapon_texture

            if self.face_direction == FaceDirection.RIGHT:
                weapon_sprite.center_x = self.center_x + 25
                weapon_sprite.angle = 0
            else:
                weapon_sprite.center_x = self.center_x - 25
                weapon_sprite.angle = 180

            weapon_sprite.center_y = self.center_y - 5
            weapon_sprite.scale = 0.8 if self.current_weapon == "pistol" else 1.2
            weapon_sprite.draw()
