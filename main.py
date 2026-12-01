from image import COLOR_BLUE, COLOR_GREEN, COLOR_WHITE, Color, Image
from lights import PointLight
from material import Material
from raytracer import Camera, RAY_BLUR, RAYS_PER_PIXEL, MAX_DEPTH, Raytracer
from scene import Scene
from sphere import Sphere
from utils import save_image_to_png
from vector import Vec3

import argparse
import json
import threading


WIDTH = 400
HEIGHT = 400
DEFAULT_THREADS = 8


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


def render_worker(worker_id, num_threads, image, camera, scene,
                  raytracer, accumulated, sample_index):
    for y in range(worker_id, HEIGHT, num_threads):
        for x in range(WIDTH):
            ray = camera.create_ray(x / WIDTH, y / HEIGHT, RAY_BLUR)
            color = raytracer.cast_ray(ray, scene, MAX_DEPTH)

            pixel_index = (y * WIDTH + x) * 3

            accumulated[pixel_index] += color.red
            accumulated[pixel_index + 1] += color.green
            accumulated[pixel_index + 2] += color.blue

            image.set_pixel(
                x,
                y,
                Color(
                    accumulated[pixel_index] / sample_index,
                    accumulated[pixel_index + 1] / sample_index,
                    accumulated[pixel_index + 2] / sample_index,
                    255
                )
            )


def render_image(image, camera, scene, num_threads,
                 on_pass_complete=None):
    num_threads = min(num_threads, HEIGHT)
    raytracer = Raytracer()

    accumulated = [0.0] * (WIDTH * HEIGHT * 3)

    for sample_index in range(1, RAYS_PER_PIXEL + 1):
        errors = []

        def worker(worker_id):
            try:
                render_worker(
                    worker_id,
                    num_threads,
                    image,
                    camera,
                    scene,
                    raytracer,
                    accumulated,
                    sample_index
                )
            except Exception as error:
                errors.append(error)

        threads = [
            threading.Thread(target=worker, args=(worker_id,))
            for worker_id in range(num_threads)
        ]

        for thread in threads:
            thread.start()

        for thread in threads:
            thread.join()

        if errors:
            raise RuntimeError(
                f"Rendering failed during pass {sample_index}"
            ) from errors[0]

        print(
            f"\rPass: {sample_index}/{RAYS_PER_PIXEL} "
            f"({sample_index * 100 // RAYS_PER_PIXEL}%)",
            end="",
            flush=True
        )

        if on_pass_complete is not None:
            on_pass_complete(image, sample_index)

    print()


def main():
    parser = argparse.ArgumentParser(description="Python raytracer")
    parser.add_argument(
        "-t",
        "--threads",
        type=int,
        default=DEFAULT_THREADS,
        help=f"Number of rendering threads (default: {DEFAULT_THREADS})"
    )
    args = parser.parse_args()

    if args.threads < 1:
        parser.error("--threads must be at least 1")

    scene, camera = load_scene("scene.json")
    image = Image(WIDTH, HEIGHT)

    def save_pass(image, sample_index):
        save_image_to_png(f"out/output_{sample_index}.png", image)

    render_image(
        image,
        camera,
        scene,
        args.threads,
        on_pass_complete=save_pass
    )
    save_image_to_png("output.png", image)


if __name__ == "__main__":
    main()
