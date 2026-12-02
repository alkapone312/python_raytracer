import unittest
import math

from image import COLOR_RED
from material import Material
from ray import HitInfo, Ray
from sphere import Sphere
from vector import Vec3


class SphereTests(unittest.TestCase):
    def setUp(self):
        self.sphere = Sphere(
            Material(COLOR_RED),
            Vec3(0, 0, 0),
            1.0,
        )

    def test_ray_hits_sphere_and_returns_distance(self):
        hit = HitInfo(distance=math.inf)
        ray = Ray(Vec3(0, 0, -3), Vec3(0, 0, 1))

        result = self.sphere.hit(ray, hit)

        self.assertTrue(result)
        self.assertAlmostEqual(hit.distance, 2.0)
        self.assertEqual(hit.intersection, Vec3(0, 0, -1))

    def test_ray_misses_sphere(self):
        hit = HitInfo(distance=math.inf)
        ray = Ray(Vec3(0, 0, -3), Vec3(0, 1, 0))

        self.assertFalse(self.sphere.hit(ray, hit))

    def test_ray_starting_inside_sphere_hits_exit_surface(self):
        hit = HitInfo(distance=math.inf)
        ray = Ray(Vec3(0, 0, 0), Vec3(1, 0, 0))

        result = self.sphere.hit(ray, hit)

        self.assertTrue(result)
        self.assertAlmostEqual(hit.distance, 1.0)
        self.assertEqual(hit.normal, Vec3(1, 0, 0))

    def test_sample_surface_returns_point_on_sphere(self):
        for _ in range(20):
            point = self.sphere.sample_surface()
            distance = point.sub(self.sphere.center).length()
            self.assertAlmostEqual(distance, self.sphere.radius)


if __name__ == "__main__":
    unittest.main()
