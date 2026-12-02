import math
import random
from dataclasses import dataclass


@dataclass
class Vec3:
    x: float
    y: float
    z: float

    def cross(self, other):
        return Vec3(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x,
        )

    def dot(self, other):
        return self.x * other.x + self.y * other.y + self.z * other.z

    def add(self, other):
        return Vec3(self.x + other.x, self.y + other.y, self.z + other.z)

    def sub(self, other):
        return Vec3(self.x - other.x, self.y - other.y, self.z - other.z)

    def length(self):
        return math.sqrt(self.dot(self))

    def unit(self):
        length = self.length()
        return Vec3(self.x / length, self.y / length, self.z / length)

    def smul(self, scalar):
        return Vec3(self.x * scalar, self.y * scalar, self.z * scalar)

    def copy(self):
        return Vec3(self.x, self.y, self.z)

    @staticmethod
    def random_unit():
        v = Vec3(
            random.random() * 2 - 1,
            random.random() * 2 - 1,
            random.random() * 2 - 1,
        )
        while v.length() == 0.0:
            v = Vec3(
                random.random() * 2 - 1,
                random.random() * 2 - 1,
                random.random() * 2 - 1,
            )
        return v.unit()
