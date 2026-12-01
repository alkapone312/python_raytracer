from image import COLOR_BLUE, COLOR_GREEN, COLOR_WHITE, Color, Image
from lights import PointLight
from material import Material
from raytracer import Camera, RAY_BLUR, RAYS_PER_PIXEL, MAX_DEPTH, Raytracer
from scene import Scene
from sphere import Sphere
from utils import save_image_to_png
from vector import Vec3

import json
import sys

WIDTH = 400
HEIGHT = 400

def load_scene(filename):
    with open(filename, "r") as f:
        data = json.load(f)

    colors = {
        "green": COLOR_GREEN,
        "blue": COLOR_BLUE,
        "white": COLOR_WHITE
    }

    objects = []

    for obj in data["objects"]:
        material = Material(colors[obj["color"]])

        match obj["type"]:
            case "SPHERE":
                objects.append(Sphere(
                    material,
                    Vec3(*obj["center"]),
                    obj["radius"]
                ))

            case _:
                raise ValueError(f"Unknown object type: {obj['type']}")

    lights = []

    for light in data["lights"]:
        match light["type"]:
            case "POINT":
                lights.append(PointLight(
                    Vec3(*light["position"]),
                    colors[light["color"]],
                    light["intensity"]
                ))

            case _:
                raise ValueError(f"Unknown light type: {light['type']}")

    c = data["camera"]
    camera = Camera(
        position=Vec3(*c["position"]),
        direction=Vec3(*c["direction"]),
        up=Vec3(*c["up"]),
        fov=c["fov"],
        aspect_ratio=WIDTH / HEIGHT
    )

    return Scene(objects, lights), camera

def main():
    scene, camera = load_scene("scene.json")

    image = Image(WIDTH, HEIGHT)
    raytracer = Raytracer()

    for i in range(WIDTH):
        for j in range(HEIGHT):
            print(i * WIDTH + j, "/", WIDTH*HEIGHT)
            sys.stdout.flush()
            r = 0.0
            g = 0.0
            b = 0.0

            for k in range(RAYS_PER_PIXEL):
                ray = camera.create_ray(i / WIDTH, j / HEIGHT, RAY_BLUR)
                color = raytracer.cast_ray(ray, scene, MAX_DEPTH)
                r += color.red / RAYS_PER_PIXEL
                g += color.green / RAYS_PER_PIXEL
                b += color.blue / RAYS_PER_PIXEL

            image.set_pixel(i, j, Color(r, g, b, 255))
    save_image_to_png("output.png", image)


if __name__ == "__main__":
    main()
