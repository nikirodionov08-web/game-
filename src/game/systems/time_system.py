import arcade

class TimeSystem:

    def __init__(self):
        self.is_day = True
        self.time_transition_available = True

        self.night_overlay_alpha = 0
        self.transition_speed = 2.0
        self.is_transitioning = False
        self.target_alpha = 0

    def toggle_time(self):
        if not self.time_transition_available or self.is_transitioning:
            return False

        self.is_day = not self.is_day
        self.is_transitioning = True
        self.target_alpha = 120 if not self.is_day else 0
        return True

    def update(self, delta_time):
        if self.is_transitioning:
            if self.night_overlay_alpha < self.target_alpha:
                self.night_overlay_alpha += self.transition_speed * 100 * delta_time
                if self.night_overlay_alpha >= self.target_alpha:
                    self.night_overlay_alpha = self.target_alpha
                    self.is_transitioning = False
            elif self.night_overlay_alpha > self.target_alpha:
                self.night_overlay_alpha -= self.transition_speed * 100 * delta_time
                if self.night_overlay_alpha <= self.target_alpha:
                    self.night_overlay_alpha = self.target_alpha
                    self.is_transitioning = False

    def draw_overlay(self, window_width, window_height):
        if self.night_overlay_alpha > 0:
            arcade.draw_lrtb_rectangle_filled(
                0, window_width, window_height, 0,
                (20, 20, 60, int(self.night_overlay_alpha))
            )

    def get_background_color(self):
        if self.is_day:
            return arcade.color.SKY_BLUE
        else:
            return (20, 20, 40)
