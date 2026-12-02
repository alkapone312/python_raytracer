import math
import queue
import threading

from image import Image
from renderer import ProgressiveRenderer


class RenderSession:
    def __init__(
        self,
        scene,
        width,
        height,
        thread_count,
        preview_frame_pixel_fraction=0.0025,
    ):
        self.scene = scene
        self.width = width
        self.height = height
        self.thread_count = thread_count
        self.preview_pixels_per_frame = max(
            1,
            math.ceil(width * height * preview_frame_pixel_fraction),
        )

        self._renderer = ProgressiveRenderer()
        self._frames = queue.Queue(maxsize=1)
        self._events = queue.Queue()
        self._condition = threading.Condition()
        self._preview_lock = threading.Lock()
        self._latest_request = None
        self._active_cancel_event = None
        self._generation = 0
        self._preview_generation = 0
        self._preview_pixels = 0
        self._preview_published = 0
        self._stopping = False

        self._thread = threading.Thread(
            target=self._run,
            name="render-session",
            daemon=True,
        )
        self._thread.start()

    def request(self, camera, render_enabled=False):
        with self._condition:
            if self._stopping:
                return self._generation

            self._generation += 1
            generation = self._generation
            self._latest_request = (generation, camera, render_enabled)

            with self._preview_lock:
                self._preview_generation = generation
                self._preview_pixels = 0
                self._preview_published = 0

            if self._active_cancel_event is not None:
                self._active_cancel_event.set()

            self._condition.notify()
            return generation

    def get_latest_frame(self):
        latest_frame = None

        while True:
            try:
                latest_frame = self._frames.get_nowait()
            except queue.Empty:
                return latest_frame

    def get_events(self):
        events = []

        while True:
            try:
                events.append(self._events.get_nowait())
            except queue.Empty:
                return events

    def get_preview_progress(self, generation):
        with self._preview_lock:
            if generation != self._preview_generation:
                return 0
            return self._preview_pixels

    def close(self):
        with self._condition:
            self._stopping = True
            self._latest_request = None

            if self._active_cancel_event is not None:
                self._active_cancel_event.set()

            self._condition.notify_all()

        if self._thread.is_alive():
            self._thread.join()

    def _publish_latest_frame(self, frame):
        try:
            self._frames.put_nowait(frame)
        except queue.Full:
            try:
                self._frames.get_nowait()
            except queue.Empty:
                pass

            try:
                self._frames.put_nowait(frame)
            except queue.Full:
                pass

    def _publish_preview(self, generation, image, progress, total, final_update):
        with self._preview_lock:
            if generation < self._preview_generation:
                return

            if generation > self._preview_generation:
                self._preview_generation = generation
                self._preview_pixels = 0
                self._preview_published = 0

            self._preview_pixels = max(self._preview_pixels, progress)
            should_publish = (
                final_update
                or self._preview_pixels - self._preview_published
                >= self.preview_pixels_per_frame
            )

            if should_publish:
                self._preview_published = self._preview_pixels

        if should_publish:
            self._publish_latest_frame(
                (
                    generation,
                    "preview",
                    progress,
                    total,
                    bytes(image.screen),
                )
            )

    def _publish_sample(self, generation, cancel_event, image, sample_index):
        if cancel_event.is_set():
            return

        self._publish_latest_frame(
            (
                generation,
                "sample",
                sample_index,
                None,
                bytes(image.screen),
            )
        )

    def _run(self):
        while True:
            with self._condition:
                self._condition.wait_for(
                    lambda: self._stopping or self._latest_request is not None
                )

                if self._stopping:
                    return

                generation, camera, render_enabled = self._latest_request
                self._latest_request = None
                cancel_event = threading.Event()
                self._active_cancel_event = cancel_event

            image = Image(self.width, self.height)

            def publish_preview(
                frame_image,
                pixels_rendered,
                total_pixels,
                final_update=False,
            ):
                self._publish_preview(
                    generation,
                    frame_image,
                    pixels_rendered,
                    total_pixels,
                    final_update,
                )

            def publish_sample(frame_image, sample_index):
                self._publish_sample(
                    generation,
                    cancel_event,
                    frame_image,
                    sample_index,
                )

            try:
                completed = self._renderer.render(
                    image,
                    camera,
                    self.scene,
                    thread_count=self.thread_count,
                    cancel_event=cancel_event,
                    on_pass_complete=publish_sample if render_enabled else None,
                    on_preview_update=publish_preview if not render_enabled else None,
                    preview_pixel_count=(
                        self.width * self.height if not render_enabled else 0
                    ),
                    preview_only=not render_enabled,
                )

                if completed and not cancel_event.is_set():
                    self._events.put(("done", generation, None))
            except Exception as error:
                if not cancel_event.is_set():
                    self._events.put(("error", generation, str(error)))
            finally:
                with self._condition:
                    if self._active_cancel_event is cancel_event:
                        self._active_cancel_event = None
