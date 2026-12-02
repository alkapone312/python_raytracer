from abc import ABC, abstractmethod


class SurfaceLightSource(ABC):
    @abstractmethod
    def sample_surface(self):
        raise NotImplementedError


class Object:
    def __init__(self, material):
        self.material = material

    def hit(self, ray, info):
        raise NotImplementedError


class Light:
    def __init__(self, color):
        self.color = color

    def calculate_light_contribution(self, scene, hit):
        raise NotImplementedError


class Scene:
    def __init__(self, objects, lights):
        self.objects = objects
        self.lights = lights
        self.objects_count = len(objects)
        self.lights_count = len(lights)
