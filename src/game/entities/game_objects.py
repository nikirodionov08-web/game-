import arcade

class Portal(arcade.Sprite):
    def __init__(self, x, y, next_level_class=None):
        super().__init__()
        self.center_x = x
        self.center_y = y
        self.next_level_class = next_level_class
        self.scale = 2.0

        self.animation_frame = 0
        self.animation_speed = 0.1
        self.animation_time = 0
        self.frames = []

    def set_frames(self, frames):
        self.frames = frames
        if frames:
            self.texture = frames[0]

    def update(self, delta_time):
        if not self.frames:
            return

        self.animation_time += delta_time
        if self.animation_time >= self.animation_speed:
            self.animation_time = 0
            self.animation_frame = (self.animation_frame + 1) % len(self.frames)
            self.texture = self.frames[self.animation_frame]

class Checkpoint(arcade.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.center_x = x
        self.center_y = y
        self.scale = 1.5
        self.activated = False

    def activate(self):
        if not self.activated:
            self.activated = True
            return True
        return False

class Shop(arcade.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.center_x = x
        self.center_y = y
        self.scale = 2.0
        self.is_open = False

class Coin(arcade.Sprite):
    def __init__(self, x, y, value=1):
        super().__init__()
        self.center_x = x
        self.center_y = y
        self.scale = 1.0
        self.value = value

        self.animation_frame = 0
        self.animation_speed = 0.1
        self.animation_time = 0
        self.frames = []

    def set_frames(self, frames):
        self.frames = frames
        if frames:
            self.texture = frames[0]

    def update(self, delta_time):
        if not self.frames:
            return

        self.animation_time += delta_time
        if self.animation_time >= self.animation_speed:
            self.animation_time = 0
            self.animation_frame = (self.animation_frame + 1) % len(self.frames)
            self.texture = self.frames[self.animation_frame]

class WaterHazard(arcade.Sprite):
    def __init__(self, x, y, width, height):
        super().__init__()
        self.center_x = x + width / 2
        self.center_y = y + height / 2
        self.width = width
        self.height = height
        self.alpha = 180

class Decoration(arcade.Sprite):
    def __init__(self, x, y, texture, scale=1.0):
        super().__init__()
        self.texture = texture
        self.center_x = x
        self.center_y = y
        self.scale = scale
