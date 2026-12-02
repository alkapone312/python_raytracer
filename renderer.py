import random
import threading
import time

from image import Color
from raytracer import RAY_BLUR, RAYS_PER_PIXEL, MAX_DEPTH, Raytracer


class ProgressiveRenderer:
    """Shared progressive rendering engine used by all viewer frontends."""

    def render(
        self,
        image,
        camera,
        scene,
        thread_count=8,
        cancel_event=None,
        on_pass_complete=None,
        on_preview_update=None,
        preview_pixel_count=0,
        preview_batch_size=32,
        preview_only=False,
    ):
        if thread_count < 1:
            raise ValueError("thread_count must be at least 1")
        if preview_pixel_count < 0:
            raise ValueError("preview_pixel_count cannot be negative")
        if preview_batch_size < 1:
            raise ValueError("preview_batch_size must be at least 1")

        if cancel_event is None:
            cancel_event = threading.Event()

        width = image.width
        height = image.height
        if width < 1 or height < 1:
            raise ValueError("Image dimensions must be positive")

        thread_count = min(thread_count, height)
        raytracer = Raytracer()

        if on_preview_update is not None and preview_pixel_count:
            preview_completed = self._render_preview(
                image=image,
                camera=camera,
                scene=scene,
                raytracer=raytracer,
                thread_count=thread_count,
                pixel_count=preview_pixel_count,
                batch_size=preview_batch_size,
                cancel_event=cancel_event,
                callback=on_preview_update,
            )
            if not preview_completed:
                return False

        if preview_only:
            return True

        accumulated = [0.0] * (width * height * 3)

        for sample_index in range(1, RAYS_PER_PIXEL + 1):
            if cancel_event.is_set():
                return False

            errors = []

            def worker(worker_id):
                try:
                    self._render_rows(
                        worker_id=worker_id,
                        thread_count=thread_count,
                        image=image,
                        camera=camera,
                        scene=scene,
                        raytracer=raytracer,
                        accumulated=accumulated,
                        sample_index=sample_index,
                        cancel_event=cancel_event,
                    )
                except Exception as error:
                    errors.append(error)

            threads = [
                threading.Thread(
                    target=worker,
                    args=(worker_id,),
                    name=f"raytracer-{worker_id}",
                )
                for worker_id in range(thread_count)
            ]

            for thread in threads:
                thread.start()

            for thread in threads:
                thread.join()

            if cancel_event.is_set():
                return False

            if errors:
                raise RuntimeError(
                    f"Rendering failed during sample {sample_index}"
                ) from errors[0]

            if on_pass_complete is not None:
                on_pass_complete(image, sample_index)

        return True

    @staticmethod
    def _render_preview(
        image,
        camera,
        scene,
        raytracer,
        thread_count,
        pixel_count,
        batch_size,
        cancel_event,
        callback,
    ):
        width = image.width
        height = image.height
        total_pixels = width * height
        pixel_count = min(pixel_count, total_pixels)

        pixel_indices = random.sample(range(total_pixels), pixel_count)
        progress_lock = threading.Lock()
        progress = {"completed": 0}
        errors = []

        def worker(worker_id):
            try:
                for sample_position in range(
                    worker_id, pixel_count, thread_count
                ):
                    if cancel_event.is_set():
                        return

                    pixel_index = pixel_indices[sample_position]
                    x = pixel_index % width
                    y = pixel_index // width

                    ray = camera.create_ray(x / width, y / height, RAY_BLUR)
                    color = raytracer.cast_ray(ray, scene, MAX_DEPTH)

                    with progress_lock:
                        image.set_pixel(x, y, color)
                        progress["completed"] += 1
                        completed = progress["completed"]

                        if (
                            completed % batch_size == 0
                            or completed == pixel_count
                        ):
                            callback(image, completed, pixel_count)
            except Exception as error:
                errors.append(error)

        threads = [
            threading.Thread(
                target=worker,
                args=(worker_id,),
                name=f"raytracer-preview-{worker_id}",
            )
            for worker_id in range(thread_count)
        ]

        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        with progress_lock:
            callback(
                image,
                progress["completed"],
                pixel_count,
                True,
            )

        if cancel_event.is_set():
            return False

        if errors:
            raise RuntimeError("Preview pass 0 failed") from errors[0]

        return True

    @staticmethod
    def _render_rows(
        worker_id,
        thread_count,
        image,
        camera,
        scene,
        raytracer,
        accumulated,
        sample_index,
        cancel_event,
    ):
        width = image.width
        height = image.height

        for y in range(worker_id, height, thread_count):
            if cancel_event.is_set():
                return

            for x in range(width):
                if (x & 15) == 0 and cancel_event.is_set():
                    return

                ray = camera.create_ray(x / width, y / height, RAY_BLUR)
                color = raytracer.cast_ray(ray, scene, MAX_DEPTH)

                pixel_index = (y * width + x) * 3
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
                        255,
                    ),
                )
