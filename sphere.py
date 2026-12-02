import math
import random

from scene import Object, SurfaceLightSource
from vector import Vec3


class Sphere(Object, SurfaceLightSource):
    def __init__(self, material, center, radius):
        super().__init__(material)
        self.center = center
        self.radius = radius

    def sample_surface(self):
        z = random.uniform(-1.0, 1.0)
        angle = random.uniform(0.0, 2.0 * math.pi)
        radius = math.sqrt(1.0 - z * z)
        normal = Vec3(
            radius * math.cos(angle),
            z,
            radius * math.sin(angle),
        )
        return self.center.add(normal.smul(self.radius))

    def hit(self, ray, info):
        oc = ray.starting_position.sub(self.center)
        a = ray.direction.dot(ray.direction)
        b = 2.0 * oc.dot(ray.direction)
        c = oc.dot(oc) - self.radius * self.radius
        discriminant = b * b - 4.0 * a * c

        if discriminant < 0:
            return False

        t1 = (-b - math.sqrt(discriminant)) / (2.0 * a)
        t2 = (-b + math.sqrt(discriminant)) / (2.0 * a)

        if t1 < 0 and t2 < 0:
            return False

        t = math.inf
        if t1 > 0.0001:
            t = t1
        if t2 > 0.0001 and t2 < t:
            t = t2

        if t == math.inf:
            return False

        if info.distance < t or t < 0.0001:
            return False

        info.distance = t
        info.intersection = ray.starting_position.add(ray.direction.smul(t))
        info.normal = info.intersection.sub(self.center).unit()
        return True
