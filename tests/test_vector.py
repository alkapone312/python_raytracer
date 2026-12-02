import unittest

from vector import Vec3


class Vec3Tests(unittest.TestCase):
    def test_add_vectors(self):
        self.assertEqual(
            Vec3(1, 2, 3).add(Vec3(4, 5, 6)),
            Vec3(5, 7, 9),
        )

    def test_subtract_vectors(self):
        self.assertEqual(
            Vec3(5, 7, 9).sub(Vec3(1, 2, 3)),
            Vec3(4, 5, 6),
        )

    def test_dot_product(self):
        self.assertEqual(Vec3(1, 2, 3).dot(Vec3(4, 5, 6)), 32)

    def test_vector_length(self):
        self.assertAlmostEqual(Vec3(2, 3, 6).length(), 7.0)

    def test_unit_vector_has_length_one(self):
        result = Vec3(3, 0, 4).unit()

        self.assertAlmostEqual(result.length(), 1.0)
        self.assertEqual(result, Vec3(0.6, 0.0, 0.8))


if __name__ == "__main__":
    unittest.main()
