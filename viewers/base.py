from abc import ABC, abstractmethod


class Viewer(ABC):
    """Common interface for render output frontends."""

    @abstractmethod
    def run(self, scene, camera, thread_count):
        """Render or display the supplied scene and camera."""
        raise NotImplementedError
