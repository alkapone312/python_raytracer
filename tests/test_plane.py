import math
import unittest

from image import COLOR_WHITE
from material import Material
from plane import Plane
from ray import HitInfo, Ray
from vector import Vec3


class PlaneTests(unittest.TestCase):
    def setUp(self):
        self.plane = Plane(
            Material(COLOR_WHITE),
            Vec3(0, 0, 0),
            Vec3(0, 1, 0),
            4,
            6,
        )

    def test_ray_hits_plane(self):
        hit = HitInfo(distance=math.inf)
        ray = Ray(Vec3(0, 2, 0), Vec3(0, -1, 0))

        result = self.plane.hit(ray, hit)

        self.assertTrue(result)
        self.assertAlmostEqual(hit.distance, 2.0)
        self.assertEqual(hit.intersection, Vec3(0, 0, 0))
        self.assertEqual(hit.normal, Vec3(0, 1, 0))

    def test_ray_parallel_to_plane_does_not_hit(self):
        hit = HitInfo(distance=math.inf)
        ray = Ray(Vec3(0, 1, 0), Vec3(1, 0, 0))

        self.assertFalse(self.plane.hit(ray, hit))

    def test_ray_outside_rectangle_does_not_hit(self):
        hit = HitInfo(distance=math.inf)
        ray = Ray(Vec3(3, 2, 0), Vec3(0, -1, 0))

        self.assertFalse(self.plane.hit(ray, hit))

    def test_plane_respects_existing_closest_hit_distance(self):
        hit = HitInfo(distance=1.0)
        ray = Ray(Vec3(0, 2, 0), Vec3(0, -1, 0))

        self.assertFalse(self.plane.hit(ray, hit))
        self.assertEqual(hit.distance, 1.0)

    def test_zero_normal_is_rejected(self):
        with self.assertRaises(ValueError):
            Plane(
                Material(COLOR_WHITE),
                Vec3(0, 0, 0),
                Vec3(0, 0, 0),
                4,
                6,
            )


if __name__ == "__main__":
    unittest.main()
