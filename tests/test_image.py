import unittest

from image import (
    COLOR_TRANSPARENT,
    COLOR_BLACK,
    COLOR_WHITE,
    OUT_OF_BOUNDS,
    SUCCESS,
    Color,
    Image,
)


class ImageTests(unittest.TestCase):
    def test_color_channels_are_clamped(self):
        self.assertEqual(Color(-10, 300, 128, 500), Color(0, 255, 128, 255))

    def test_add_color_clamps_result(self):
        result = Color(200, 100, 50).add_color(Color(100, 200, 25))

        self.assertEqual(result, Color(255, 255, 75))

    def test_set_and_get_pixel(self):
        image = Image(2, 2)

        result = image.set_pixel(1, 0, Color(10, 20, 30))
        status, color = image.get_pixel(1, 0)

        self.assertEqual(result, SUCCESS)
        self.assertEqual(status, SUCCESS)
        self.assertEqual(color, Color(10, 20, 30))

    def test_pixel_access_outside_image_returns_error(self):
        image = Image(2, 2)

        self.assertEqual(image.set_pixel(2, 0, COLOR_WHITE), OUT_OF_BOUNDS)
        status, color = image.get_pixel(-1, 0)

        self.assertEqual(status, OUT_OF_BOUNDS)
        self.assertIsNone(color)

    def test_new_image_pixels_are_black(self):
        image = Image(1, 1)

        status, color = image.get_pixel(0, 0)

        self.assertEqual(status, SUCCESS)
        self.assertEqual(color, COLOR_TRANSPARENT)


if __name__ == "__main__":
    unittest.main()
