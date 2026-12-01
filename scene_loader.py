import json

from image import COLOR_BLUE, COLOR_GREEN, COLOR_WHITE
from lights import PointLight
from material import Material
from raytracer import Camera
from scene import Scene
from sphere import Sphere
from vector import Vec3


def load_scene(filename, width, height):
    with open(filename, "r", encoding="utf-8") as file:
        data = json.load(file)

    colors = {
        "green": COLOR_GREEN,
        "blue": COLOR_BLUE,
        "white": COLOR_WHITE,
    }

    objects = []
    for obj in data["objects"]:
        try:
            material = Material(colors[obj["color"]])
        except KeyError as error:
            raise ValueError(f"Unknown object color: {obj.get('color')}") from error

        match obj["type"]:
            case "SPHERE":
                objects.append(
                    Sphere(
                        material,
                        Vec3(*obj["center"]),
                        obj["radius"],
                    )
                )
            case _:
                raise ValueError(f"Unknown object type: {obj['type']}")

    lights = []
    for light in data["lights"]:
        try:
            light_color = colors[light["color"]]
        except KeyError as error:
            raise ValueError(f"Unknown light color: {light.get('color')}") from error

        match light["type"]:
            case "POINT":
                lights.append(
                    PointLight(
                        Vec3(*light["position"]),
                        light_color,
                        light["intensity"],
                    )
                )
            case _:
                raise ValueError(f"Unknown light type: {light['type']}")

    camera_data = data["camera"]
    camera = Camera(
        position=Vec3(*camera_data["position"]),
        direction=Vec3(*camera_data["direction"]),
        up=Vec3(*camera_data["up"]),
        fov=camera_data["fov"],
        aspect_ratio=width / height,
    )

    return Scene(objects, lights), camera
