from src.game.levels.modern_level import ModernLevel
import arcade

class NewLevel2(ModernLevel):
    def __init__(self):
        super().__init__()
        self.level_width = 6000
        self.level_height = 1000
        from src.game.levels.new_level3 import NewLevel3
        self.next_level_class = NewLevel3

    def setup(self):
        super().setup()
        self._setup_background("background2")

    def _build_level(self):
        self._create_ground(0, self.level_width)

        self._create_platform(350, 200, 3)
        self._add_enemy(380, 280, "mob2")

        self._create_platform(600, 350, 2)
        self._add_coins(630, 430, 3)

        self._create_platform(900, 250, 3)
        self._add_enemy(930, 330, "mob2")

        self._add_water(1100, 0, 250)

        self._create_platform(1400, 200, 4)
        self._add_coins(1450, 280, 3)
        self._add_enemy(1550, 280, "mob2")

        self._add_checkpoint(1750, 300)

        self._create_platform(2000, 300, 3)
        self._add_enemy(2030, 380, "mob2")

        self._create_platform(2300, 400, 2)
        self._add_coins(2330, 480, 2)

        self._create_platform(2600, 250, 4)
        self._add_enemy(2650, 330, "mob2")
        self._add_coins(2700, 330, 2)

        self._add_water(2900, 0, 300)

        self._create_platform(3250, 200, 3)
        self._add_shop(3300, 280)

        self._create_platform(3600, 350, 3)
        self._add_enemy(3630, 430, "mob2")

        self._create_platform(3900, 300, 2)
        self._add_coins(3930, 380, 3)

        self._add_checkpoint(4100, 400)

        self._create_platform(4300, 250, 4)
        self._add_enemy(4350, 330, "mob2")
        self._add_enemy(4450, 330, "mob2")

        self._add_water(4650, 0, 200)

        self._create_platform(4900, 200, 3)
        self._add_coins(4930, 280, 2)

        self._create_platform(5200, 350, 3)
        self._add_enemy(5230, 430, "mob2")

        self._create_platform(5500, 250, 5)
        self._add_portal(5650, 350)

        self._add_decoration(500, 150, "tree_3", 0.9)
        self._add_decoration(1000, 150, "stone_1", 0.7)
        self._add_decoration(1600, 150, "tree_4", 0.8)
        self._add_decoration(2200, 150, "stone_2", 0.6)
        self._add_decoration(2800, 150, "tree_5", 1.0)
        self._add_decoration(3400, 150, "stone_3", 0.8)
        self._add_decoration(4000, 150, "tree_3", 0.9)
        self._add_decoration(4600, 150, "stone_1", 0.7)
        self._add_decoration(5200, 150, "tree_4", 0.8)
