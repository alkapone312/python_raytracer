import math

from scene import Object
from vector import Vec3


class Plane(Object):
    def __init__(self, material, center, normal, width, height):
        super().__init__(material)
        if normal.length() == 0:
            raise ValueError("Plane normal cannot be zero")
        if width <= 0 or height <= 0:
            raise ValueError("Plane dimensions must be positive")

        self.center = center
        self.normal = normal.unit()
        self.width = width
        self.height = height

        reference = (
            Vec3(0, 0, 1)
            if abs(self.normal.dot(Vec3(0, 1, 0))) > 0.999
            else Vec3(0, 1, 0)
        )
        self.right = self.normal.cross(reference).unit()
        self.up = self.right.cross(self.normal).unit()

    def hit(self, ray, info):
        denominator = self.normal.dot(ray.direction)
        if abs(denominator) < 1e-8:
            return False

        distance = self.center.sub(ray.starting_position).dot(self.normal) / denominator
        if distance <= 0.0001 or distance >= info.distance:
            return False

        intersection = ray.starting_position.add(ray.direction.smul(distance))
        offset = intersection.sub(self.center)

        horizontal = abs(offset.dot(self.right))
        vertical = abs(offset.dot(self.up))
        if horizontal > self.width / 2 or vertical > self.height / 2:
            return False

        info.distance = distance
        info.intersection = intersection
        info.normal = self.normal
        
        return True
