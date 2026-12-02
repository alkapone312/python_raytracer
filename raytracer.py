import math
import random
from dataclasses import dataclass

from image import COLOR_BLACK
from ray import HitInfo, Ray
from vector import Vec3


RAYS_PER_PIXEL = 50
RAY_BLUR = 0.003
MAX_DEPTH = 10


@dataclass
class Camera:
    position: Vec3
    direction: Vec3
    up: Vec3
    fov: float
    aspect_ratio: float

    def create_ray(self, v_x, v_y, square):
        square_x = square * (random.random() * 2 - 1)
        square_y = square * (random.random() * 2 - 1)

        viewport_x = self.direction.cross(self.up).unit()
        viewport_y = self.direction.cross(viewport_x).unit()
        pixel_coord = viewport_x.smul(
            (v_x - 0.5) * self.aspect_ratio + square_x
        ).add(viewport_y.smul(0.5 - v_y + square_y))

        direction = pixel_coord.sub(self.direction).unit()
        
        return Ray(self.position, direction)

    def copy(self):
        return Camera(
            position=Vec3(self.position.x, self.position.y, self.position.z),
            direction=Vec3(self.direction.x, self.direction.y, self.direction.z),
            up=Vec3(self.up.x, self.up.y, self.up.z),
            fov=self.fov,
            aspect_ratio=self.aspect_ratio,
        )


class Raytracer:
    def calculate_lighting(self, scene, hit):
        result = COLOR_BLACK
        for light in scene.lights:
            contribution = light.calculate_light_contribution(scene, hit)
            result = result.add_color(contribution)
        return result

    def cast_ray(self, ray, scene, depth=0):
        hit = HitInfo(distance=math.inf)
        closest_obj = None
        for obj in scene.objects:
            temp_hit = HitInfo(distance=math.inf)

            if obj.hit(ray, temp_hit):
                if 0 < temp_hit.distance < hit.distance:
                    hit = temp_hit
                    closest_obj = obj

        if closest_obj is None:
            return COLOR_BLACK

        light_color = self.calculate_lighting(scene, hit)
        surface_color = light_color.multiply_color(
            closest_obj.material.base_color
        )

        if depth >= MAX_DEPTH:
            return surface_color

        random_direction = hit.normal.add(Vec3.random_unit())
        if random_direction.dot(hit.normal) < 0.0:
            random_direction = random_direction.smul(-1)

        origin = hit.intersection.add(
            hit.normal.smul(0.001)
        )

        bounce_color = self.cast_ray(
            Ray(origin, random_direction),
            scene,
            depth + 1
        )
        bounce_color = bounce_color.multiply_color(
            closest_obj.material.base_color
        )

        return surface_color.add_color(bounce_color)
