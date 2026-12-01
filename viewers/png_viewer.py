from pathlib import Path

from image import Image
from raytracer import RAYS_PER_PIXEL
from renderer import ProgressiveRenderer
from utils import save_image_to_png
from viewers.base import Viewer


class PngViewer(Viewer):
    """Batch viewer: save a PNG snapshot after every progressive sample."""

    def __init__(
        self,
        width=400,
        height=400,
        output_path="output.png",
        samples_directory="out",
    ):
        self.width = width
        self.height = height
        self.output_path = output_path
        self.samples_directory = Path(samples_directory)
        self.renderer = ProgressiveRenderer()

    def run(self, scene, camera, thread_count):
        image = Image(self.width, self.height)
        self.samples_directory.mkdir(parents=True, exist_ok=True)

        def save_sample(sample_image, sample_index):
            sample_path = self.samples_directory / f"output_{sample_index}.png"
            save_image_to_png(str(sample_path), sample_image)

            print(
                f"\rRendering: sample {sample_index}/{RAYS_PER_PIXEL} "
                f"({sample_index * 100 // RAYS_PER_PIXEL}%) — saved {sample_path}",
                end="",
                flush=True,
            )

        completed = self.renderer.render(
            image,
            camera,
            scene,
            thread_count=thread_count,
            on_pass_complete=save_sample,
        )
        print()

        if not completed:
            return False

        save_image_to_png(self.output_path, image)
        print(f"Saved final image: {self.output_path}")
        return True
