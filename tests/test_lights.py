import unittest

from image import COLOR_BLACK, Color
from lights import AmbientLight, AreaLight, DirectionalLight, PointLight
from material import Material
from ray import HitInfo
from scene import Scene
from sphere import Sphere
from vector import Vec3


class LightTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene([], [])
        self.hit = HitInfo(
            intersection=Vec3(0, 0, 0),
            normal=Vec3(0, 1, 0),
            distance=1.0,
        )

    def test_ambient_light_scales_color_by_intensity(self):
        light = AmbientLight(Color(100, 150, 200), 0.5)

        result = light.calculate_light_contribution(self.scene, self.hit)

        self.assertEqual(result, Color(50, 75, 100))

    def test_directional_light_normalizes_direction_and_calculates_diffuse(self):
        light = DirectionalLight(
            Vec3(0, 2, 0),
            Color(100, 150, 200),
            0.5,
        )

        result = light.calculate_light_contribution(self.scene, self.hit)

        self.assertEqual(light.direction, Vec3(0, 1, 0))
        self.assertEqual(result, Color(50, 75, 100))

    def test_directional_light_rejects_zero_direction(self):
        with self.assertRaises(ValueError):
            DirectionalLight(Vec3(0, 0, 0), Color(255, 255, 255), 1.0)

    def test_point_light_returns_black_when_behind_surface(self):
        light = PointLight(
            Vec3(0, -2, 0),
            Color(255, 255, 255),
            1.0,
        )

        result = light.calculate_light_contribution(self.scene, self.hit)

        self.assertEqual(result, COLOR_BLACK)

    def test_area_light_rejects_invalid_emitter(self):
        with self.assertRaises(TypeError):
            AreaLight(object(), Color(255, 255, 255), 1.0)


if __name__ == "__main__":
    unittest.main()
