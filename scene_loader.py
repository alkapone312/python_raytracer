import json

from image import COLOR_BLUE, COLOR_GREEN, COLOR_RED, COLOR_WHITE
from lights import AmbientLight, AreaLight, DirectionalLight, PointLight
from material import Material
from plane import Plane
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
        "red": COLOR_RED,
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
            case "PLANE":
                objects.append(
                    Plane(
                        material,
                        Vec3(*obj["center"]),
                        Vec3(*obj["normal"]),
                        obj["width"],
                        obj["height"],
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
            case "DIRECTIONAL":
                lights.append(
                    DirectionalLight(
                        Vec3(*light["direction"]),
                        light_color,
                        light["intensity"],
                    )
                )
            case "AMBIENT":
                lights.append(
                    AmbientLight(
                        light_color,
                        light["intensity"],
                    )
                )
            case "AREA":
                match light["shape"]:
                    case "SPHERE":
                        emitter = Sphere(
                            Material(light_color),
                            Vec3(*light["center"]),
                            light["radius"],
                        )
                    case _:
                        raise ValueError(
                            f"Unknown area light shape: {light['shape']}"
                        )

                lights.append(
                    AreaLight(
                        emitter,
                        light_color,
                        light["intensity"],
                        light.get("samples", 32),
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
