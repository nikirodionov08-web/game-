from src.game.levels.modern_level import ModernLevel
import arcade

class NewLevel1(ModernLevel):
    def __init__(self):
        super().__init__()
        self.level_width = 5000
        self.level_height = 800
        from src.game.levels.new_level2 import NewLevel2
        self.next_level_class = NewLevel2

    def setup(self):
        super().setup()
        self._setup_background("background2")

    def _build_level(self):
        self._create_ground(0, self.level_width)

        for x in range(300, 4800, 300):
            height = (x // 300) % 3 + 1
            self._create_platform(x, 100 + height * 100, 3)

        self._add_coins(500, 300, 3)
        self._add_coins(1200, 400, 2)
        self._add_coins(2000, 350, 4)
        self._add_coins(3000, 450, 3)

        self._add_enemy(800, 250)
        self._add_enemy(1500, 350)
        self._add_enemy(2500, 300)
        self._add_enemy(3500, 400)

        self._add_checkpoint(1000, 350)
        self._add_shop(1800, 280)
        self._add_checkpoint(3200, 450)

        self._add_water(2200, 0, 300)
        self._add_water(3800, 0, 250)

        self._create_platform(4500, 250, 5)
        self._add_portal(4650, 350)
