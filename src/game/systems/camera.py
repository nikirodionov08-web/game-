import arcade

class CameraSystem:

    def __init__(self, window_width, window_height, level_width, level_height):
        self.game_camera = arcade.Camera2D()
        self.gui_camera = arcade.Camera2D()

        self.window_width = window_width
        self.window_height = window_height
        self.level_width = level_width
        self.level_height = level_height

        self.camera_speed = 0.2
        self.dead_zone = 100

    def update(self, player_x, player_y, delta_time):
        target_x = player_x - self.window_width / 2
        target_y = player_y - self.window_height / 2

        target_x = max(0, min(target_x, self.level_width - self.window_width))
        target_y = max(0, min(target_y, self.level_height - self.window_height))

        current_x, current_y = self.game_camera.position
        new_x = current_x + (target_x - current_x) * self.camera_speed
        new_y = current_y + (target_y - current_y) * self.camera_speed

        self.game_camera.position = (new_x, new_y)

    def use_game_camera(self):
        self.game_camera.use()

    def use_gui_camera(self):
        self.gui_camera.use()

    def mouse_coordinates_to_world(self, mouse_x, mouse_y):
        cam_x, cam_y = self.game_camera.position
        world_x = mouse_x + cam_x
        world_y = mouse_y + cam_y
        return world_x, world_y
