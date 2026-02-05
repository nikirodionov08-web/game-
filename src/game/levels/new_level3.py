from src.game.levels.modern_level import ModernLevel
import arcade

class NewLevel3(ModernLevel):
    def __init__(self):
        super().__init__()
        self.level_width = 5500
        self.level_height = 1000
        from src.game.levels.boss_level import BossLevel
        self.next_level_class = BossLevel

    def setup(self):
        super().setup()
        bg3 = self.resource_manager.objects.get("background3")
        if bg3:
            self._setup_background("background3")
        else:
            self._setup_background("background2")

    def _build_level(self):
        self._create_ground(0, self.level_width)

        self._create_platform(300, 200, 3)
        self._add_enemy(330, 280, "normal")

        self._create_platform(550, 300, 2)
        self._add_coins(580, 380, 2)

        self._create_platform(800, 200, 3)
        self._add_enemy(830, 280, "mob2")
        self._add_coins(880, 280, 2)

        self._add_water(1050, 0, 200)

        self._create_platform(1300, 250, 4)
        self._add_enemy(1350, 330, "normal")
        self._add_enemy(1450, 330, "mob2")

        self._add_checkpoint(1600, 350)

        self._create_platform(1800, 350, 3)
        self._add_coins(1830, 430, 3)

        self._create_platform(2100, 250, 2)
        self._add_enemy(2130, 330, "mob2")

        self._create_platform(2400, 400, 3)
        self._add_enemy(2430, 480, "normal")

        self._add_water(2650, 0, 250)

        self._create_platform(2950, 200, 4)
        self._add_shop(3050, 280)

        self._create_platform(3300, 300, 2)
        self._add_coins(3330, 380, 2)

        self._create_platform(3600, 250, 3)
        self._add_enemy(3630, 330, "mob2")

        self._create_platform(3900, 350, 2)
        self._add_enemy(3930, 430, "normal")

        self._add_checkpoint(4100, 450)

        self._create_platform(4300, 300, 4)
        self._add_enemy(4350, 380, "mob2")
        self._add_enemy(4450, 380, "normal")
        self._add_coins(4550, 380, 2)

        self._add_water(4650, 0, 200)

        self._create_platform(4900, 250, 3)
        self._add_enemy(4930, 330, "mob2")
        self._add_enemy(4980, 330, "mob2")

        self._create_platform(5200, 350, 4)
        self._add_coins(5250, 430, 3)

        self._create_platform(5500, 250, 5)
        self._add_portal(5650, 350)

        self._add_decoration(400, 150, "tree_3", 0.8)
        self._add_decoration(900, 150, "stone_2", 0.7)
        self._add_decoration(1400, 150, "tree_4", 0.9)
        self._add_decoration(2000, 150, "stone_1", 0.6)
        self._add_decoration(2500, 150, "tree_5", 1.0)
        self._add_decoration(3100, 150, "stone_3", 0.8)
        self._add_decoration(3700, 150, "tree_3", 0.7)
        self._add_decoration(4200, 150, "stone_2", 0.9)
        self._add_decoration(4800, 150, "tree_4", 0.8)
        self._add_decoration(5300, 150, "stone_1", 0.7)
