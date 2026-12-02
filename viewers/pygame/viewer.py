import pygame

from image import Image
from raytracer import RAYS_PER_PIXEL
from utils import save_image_to_png
from viewers.base import Viewer
from viewers.pygame.camera_controller import CameraController
from viewers.pygame.display import PygameDisplay
from viewers.pygame.input_handler import InputHandler
from viewers.pygame.render_session import RenderSession


PREVIEW_FRAME_PIXEL_FRACTION = 0.0025


class PygameViewer(Viewer):
    def __init__(self, width=400, height=400, output_path="output.png"):
        self.width = width
        self.height = height
        self.output_path = output_path
        self.camera_controller = CameraController()

    def run(self, scene, camera, thread_count):
        pygame.init()
        pygame.display.set_caption("Python Raytracer")
        pygame.event.set_grab(False)
        pygame.mouse.set_visible(True)

        self.camera = camera
        self.current_frame = bytes(self.width * self.height * 4)
        self.render_status = "Starting render..."
        self.render_enabled = False
        self.render_request_mode = False
        self.camera_revision = 0
        self.render_request_revision = 0
        self.displayed_generation = 0
        self.job_active = True

        self.display = PygameDisplay(self.width, self.height, self.output_path)
        self.input = InputHandler(
            self.width,
            self.height,
            self._save_current_view,
            self._toggle_render,
        )
        self.clock = pygame.time.Clock()
        self.render_session = RenderSession(
            scene=scene,
            width=self.width,
            height=self.height,
            thread_count=thread_count,
            preview_frame_pixel_fraction=PREVIEW_FRAME_PIXEL_FRACTION,
        )
        self.current_generation = self.render_session.request(
            self.camera,
            render_enabled=self.render_enabled,
        )

        try:
            self._run_loop()
        finally:
            self.render_session.close()
            pygame.quit()

    def _run_loop(self):
        while self.input.running:
            delta_time = min(self.clock.tick(60) / 1000.0, 0.05)
            if not self.input.process_events():
                break

            moving = self._update_camera(delta_time)
            self._update_rendering(moving)
            self.display.draw(
                self.display.frame_surface,
                self.render_status,
                self.render_enabled,
            )

    def _toggle_render(self):
        self.render_enabled = not self.render_enabled
        self._request_render()
        mode_name = "Render" if self.render_enabled else "Preview"
        self.render_status = f"Switching to {mode_name} mode..."

    def _save_current_view(self):
        image = Image(self.width, self.height)
        image.screen[:] = self.current_frame

        try:
            save_image_to_png(self.output_path, image)
            self.render_status = f"Saved {self.output_path}"
        except OSError as error:
            self.render_status = f"PNG save failed: {error}"

    def _update_camera(self, delta_time):
        keys, mouse_delta = self.input.camera_input()
        updated_camera, moving = self.camera_controller.update(
            self.camera,
            keys,
            delta_time,
            mouse_delta,
        )

        if moving:
            self.camera = updated_camera
            self.camera_revision += 1

        return moving

    def _request_render(self):
        self.render_request_revision = self.camera_revision
        self.render_request_mode = self.render_enabled
        self.current_generation = self.render_session.request(
            self.camera,
            render_enabled=self.render_enabled,
        )
        self.job_active = True

    def _update_rendering(self, moving):
        if moving:
            if self.render_enabled:
                if not self.job_active:
                    self._request_render()
            elif (
                self.render_session.get_preview_progress(self.current_generation)
                >= self.render_session.preview_pixels_per_frame
            ):
                self._request_render()

            self.render_status = (
                "Camera moving — newest view queued"
                if self.render_enabled
                else "Live preview: updating"
            )
        elif (
            not self.render_enabled
            and self.camera_revision != self.render_request_revision
        ):
            self._request_render()

        frame = self.render_session.get_latest_frame()
        if frame is not None:
            generation, phase, progress, total, image = frame

            if generation >= self.displayed_generation:
                self.displayed_generation = generation
                self.current_frame = image
                self.display.frame_surface = self.display.make_frame_surface(image)

                if phase == "preview":
                    self.render_status = "Live preview"
                else:
                    self.render_status = (
                        f"Rendering: sample {progress}/{RAYS_PER_PIXEL}"
                    )

        for event_type, generation, message in self.render_session.get_events():
            if generation != self.current_generation:
                continue

            if event_type == "done":
                self.job_active = False
                self._handle_render_completion(moving)
            elif event_type == "error":
                self.job_active = False
                self._handle_render_error(message, moving)

    def _handle_render_completion(self, moving):
        request_is_stale = (
            self.camera_revision != self.render_request_revision
            and (self.render_enabled or not moving)
        )
        if self.render_enabled != self.render_request_mode or request_is_stale:
            self._request_render()
            mode_name = "Render" if self.render_enabled else "Preview"
            self.render_status = f"Starting latest {mode_name}..."
        elif self.render_enabled:
            self.render_status = f"Render complete: {RAYS_PER_PIXEL} samples"
        else:
            self.render_status = "Preview ready"

    def _handle_render_error(self, message, moving):
        request_is_stale = (
            self.camera_revision != self.render_request_revision
            and (self.render_enabled or not moving)
        )
        if self.render_enabled != self.render_request_mode or request_is_stale:
            self._request_render()
        else:
            self.render_status = f"Render error: {message}"
