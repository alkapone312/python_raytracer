import math

from image import COLOR_BLACK, Color
from ray import HitInfo, Ray
from scene import Light


SHADOW_EPSILON = 0.001


class PointLight(Light):
    def __init__(self, position, color, intensity):
        super().__init__(color)
        self.position = position
        self.intensity = intensity

    def calculate_light_contribution(self, scene, hit):
        to_light = self.position.sub(hit.intersection)
        distance = to_light.length()
        if distance <= SHADOW_EPSILON:
            return COLOR_BLACK

        light_direction = to_light.smul(1.0 / distance)
        diffuse = hit.normal.dot(light_direction)
        if diffuse <= 0.0:
            return COLOR_BLACK

        shadow_ray = Ray(
            hit.intersection.add(hit.normal.smul(SHADOW_EPSILON)),
            light_direction,
        )

        for obj in scene.objects:
            shadow_hit = HitInfo(distance=math.inf)
            if obj.hit(shadow_ray, shadow_hit):
                if SHADOW_EPSILON < shadow_hit.distance < distance:
                    return COLOR_BLACK

        attenuation = 1 / distance ** 2
        factor = diffuse * attenuation * self.intensity

        return Color(
            min(255.0, self.color.red * factor),
            min(255.0, self.color.green * factor),
            min(255.0, self.color.blue * factor),
            255,
        )
