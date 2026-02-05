from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "resources"
IMAGES_DIR = ASSETS_DIR / "images"
AUDIO_DIR = ASSETS_DIR / "audio"

AVAILABLE_RESOLUTIONS = [
    (1280, 720),
    (1600, 900),
    (1920, 1080),
    (2560, 1440),
]

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
SCREEN_TITLE = "Врата Времени"
current_resolution_index = 0

def init_native_resolution():
    global SCREEN_WIDTH, SCREEN_HEIGHT
    try:
        import pyglet
        display = pyglet.canvas.get_display()
        screen = display.get_default_screen()

        SCREEN_WIDTH = screen.width
        SCREEN_HEIGHT = screen.height

        print(f"Native resolution detected (Logical): {SCREEN_WIDTH}x{SCREEN_HEIGHT}")
    except Exception as e:
        SCREEN_WIDTH = 1280
        SCREEN_HEIGHT = 720
        print(f"Display detection fallback: {SCREEN_WIDTH}x{SCREEN_HEIGHT}")

MENU_BUTTON_WIDTH = 300
MENU_BUTTON_HEIGHT = 60
MENU_BUTTON_SPACING = 20

BUTTON_COLOR = (34, 139, 34)
BUTTON_HOVER_COLOR = (50, 205, 50)
BUTTON_TEXT_COLOR = (255, 255, 255)
MENU_TITLE_COLOR = (255, 215, 0)

MUSIC_VOLUME = 0.5
SOUND_VOLUME = 0.7

FPS = 60

current_music_player = None

def set_resolution(width, height):
    global SCREEN_WIDTH, SCREEN_HEIGHT
    SCREEN_WIDTH = width
    SCREEN_HEIGHT = height

def get_next_resolution():
    global current_resolution_index
    current_resolution_index = (current_resolution_index + 1) % len(AVAILABLE_RESOLUTIONS)
    return AVAILABLE_RESOLUTIONS[current_resolution_index]

def get_current_resolution():
    return AVAILABLE_RESOLUTIONS[current_resolution_index]
