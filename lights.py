import math
import random

from image import COLOR_BLACK, Color
from ray import HitInfo, Ray
from scene import Light, SurfaceLightSource


SHADOW_EPSILON = 0.001


def is_shadowed(scene, origin, direction, max_distance=math.inf):
    shadow_ray = Ray(origin, direction)

    for obj in scene.objects:
        shadow_hit = HitInfo(distance=math.inf)
        if obj.hit(shadow_ray, shadow_hit):
            if SHADOW_EPSILON < shadow_hit.distance < max_distance:
                return True

    return False


def scale_color(color, factor):
    return Color(
        min(255.0, color.red * factor),
        min(255.0, color.green * factor),
        min(255.0, color.blue * factor),
        255,
    )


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

        shadow_origin = hit.intersection.add(
            hit.normal.smul(SHADOW_EPSILON)
        )
        if is_shadowed(scene, shadow_origin, light_direction, distance):
            return COLOR_BLACK

        attenuation = 1.0 / distance ** 2
        return scale_color(self.color, diffuse * attenuation * self.intensity)


class DirectionalLight(Light):
    def __init__(self, direction, color, intensity):
        super().__init__(color)
        if direction.length() == 0:
            raise ValueError("Directional light direction cannot be zero")
        self.direction = direction.unit()
        self.intensity = intensity

    def calculate_light_contribution(self, scene, hit):
        light_direction = self.direction
        diffuse = hit.normal.dot(light_direction)
        if diffuse <= 0.0:
            return COLOR_BLACK

        shadow_origin = hit.intersection.add(
            hit.normal.smul(SHADOW_EPSILON)
        )
        if is_shadowed(scene, shadow_origin, light_direction):
            return COLOR_BLACK

        return scale_color(self.color, diffuse * self.intensity)


class AmbientLight(Light):
    def __init__(self, color, intensity):
        super().__init__(color)
        self.intensity = intensity

    def calculate_light_contribution(self, scene, hit):
        return scale_color(self.color, self.intensity)


class AreaLight(Light):
    def __init__(self, emitter, color, intensity, samples=32):
        super().__init__(color)
        if not isinstance(emitter, SurfaceLightSource):
            raise TypeError("Area light emitter must implement SurfaceLightSource")
        if samples < 1:
            raise ValueError("Area light samples must be at least 1")
        self.emitter = emitter
        self.intensity = intensity
        self.samples = samples

    def calculate_light_contribution(self, scene, hit):
        result = COLOR_BLACK
        shadow_origin = hit.intersection.add(
            hit.normal.smul(SHADOW_EPSILON)
        )

        for _ in range(self.samples):
            sample_position = self.emitter.sample_surface()
            to_light = sample_position.sub(hit.intersection)
            distance = to_light.length()
            if distance <= SHADOW_EPSILON:
                continue

            light_direction = to_light.smul(1.0 / distance)
            diffuse = hit.normal.dot(light_direction)
            if diffuse <= 0.0:
                continue

            if is_shadowed(scene, shadow_origin, light_direction, distance):
                continue

            attenuation = 1.0 / distance ** 2
            sample_color = scale_color(
                self.color,
                diffuse * attenuation * self.intensity / self.samples,
            )
            result = result.add_color(sample_color)

        return result
