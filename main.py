import argparse
import os

from scene_loader import load_scene
from viewers.png_viewer import PngViewer


WIDTH = 400
HEIGHT = 400
DEFAULT_THREADS = 8


def parse_args():
    parser = argparse.ArgumentParser(
        description="Python raytracer with interchangeable viewers"
    )
    parser.add_argument(
        "-s",
        "--scene",
        type=str,
        default="scene.json",
        help="File name of scene description"
    )
    parser.add_argument(
        "--viewer",
        choices=("png", "pygame"),
        default="pygame",
        help="Output frontend: batch PNG render or interactive Pygame window",
    )
    parser.add_argument(
        "-t",
        "--threads",
        type=int,
        default=DEFAULT_THREADS,
        help=f"Number of rendering threads (default: {DEFAULT_THREADS})",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="output.png",
        help="PNG output path (PNG viewer and Pygame save action)",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    if args.threads < 1:
        raise SystemExit("--threads must be at least 1")

    if not os.path.isfile(args.scene):
        raise SystemExit("provided --scene file does not exist!")

    scene, camera = load_scene(args.scene, WIDTH, HEIGHT)

    if args.viewer == "png":
        viewer = PngViewer(WIDTH, HEIGHT, args.output)
    else:
        from viewers.pygame import PygameViewer

        viewer = PygameViewer(WIDTH, HEIGHT, args.output)

    viewer.run(scene, camera, args.threads)


if __name__ == "__main__":
    main()
