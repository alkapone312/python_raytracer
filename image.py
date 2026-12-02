from dataclasses import dataclass

SUCCESS = 0
OUT_OF_BOUNDS = 1

@dataclass
class Color:
    red: int
    green: int
    blue: int
    alpha: int = 255

    def __post_init__(self):
        self.red = max(0, min(255, int(self.red)))
        self.green = max(0, min(255, int(self.green)))
        self.blue = max(0, min(255, int(self.blue)))
        self.alpha = max(0, min(255, int(self.alpha)))

    def add_color(self, other):
        return Color(
            min(255, self.red + other.red),
            min(255, self.green + other.green),
            min(255, self.blue + other.blue),
            self.alpha,
        )

    def multiply_color(self, other):
        return Color(
            self.red * other.red // 255,
            self.green * other.green // 255,
            self.blue * other.blue // 255,
            self.alpha,
        )

COLOR_TRANSPARENT = Color(0, 0, 0, 0)
COLOR_BLACK = Color(0, 0, 0, 255)
COLOR_WHITE = Color(255, 255, 255, 255)
COLOR_RED = Color(255, 0, 0, 255)
COLOR_GREEN = Color(0, 255, 0, 255)
COLOR_BLUE = Color(0, 0, 255, 255)

class Image:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.screen = bytearray(width * height * 4)

    def set_pixel(self, x, y, color):
        if x < 0 or y < 0 or x >= self.width or y >= self.height:
            return OUT_OF_BOUNDS

        index = (y * self.width + x) * 4
        self.screen[index:index + 4] = bytes(
            (color.red, color.green, color.blue, color.alpha)
        )
        return SUCCESS

    def get_pixel(self, x, y):
        if x < 0 or y < 0 or x >= self.width or y >= self.height:
            return OUT_OF_BOUNDS, None

        index = (y * self.width + x) * 4
        return SUCCESS, Color(*self.screen[index:index + 4])
