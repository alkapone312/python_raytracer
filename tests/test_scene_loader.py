import json
import os
import tempfile
import unittest

from lights import AmbientLight, DirectionalLight, PointLight
from plane import Plane
from scene_loader import load_scene
from sphere import Sphere


class SceneLoaderTests(unittest.TestCase):
    def write_scene(self, data):
        file = tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            suffix=".json",
            delete=False,
        )
        json.dump(data, file)
        file.close()
        self.addCleanup(os.unlink, file.name)
        return file.name

    def base_scene(self):
        return {
            "objects": [
                {
                    "type": "SPHERE",
                    "center": [0, 0, 0],
                    "radius": 1,
                    "color": "red",
                }
            ],
            "lights": [
                {
                    "type": "AMBIENT",
                    "color": "white",
                    "intensity": 0.2,
                }
            ],
            "camera": {
                "position": [0, 0, -5],
                "direction": [0, 0, 1],
                "up": [0, 1, 0],
                "fov": 60,
            },
        }

    def test_loads_objects_lights_and_camera(self):
        filename = self.write_scene(self.base_scene())

        scene, camera = load_scene(filename, 800, 400)

        self.assertEqual(len(scene.objects), 1)
        self.assertIsInstance(scene.objects[0], Sphere)
        self.assertIsInstance(scene.lights[0], AmbientLight)
        self.assertEqual(camera.aspect_ratio, 2.0)

    def test_loads_plane_object(self):
        data = self.base_scene()
        data["objects"] = [
            {
                "type": "PLANE",
                "center": [0, -1, 0],
                "normal": [0, 1, 0],
                "width": 10,
                "height": 10,
                "color": "white",
            }
        ]
        filename = self.write_scene(data)

        scene, _ = load_scene(filename, 400, 400)

        self.assertIsInstance(scene.objects[0], Plane)
        self.assertEqual(scene.objects[0].width, 10)
        self.assertEqual(scene.objects[0].height, 10)

    def test_loads_point_and_directional_lights(self):
        data = self.base_scene()
        data["lights"] = [
            {
                "type": "POINT",
                "position": [1, 2, 3],
                "color": "white",
                "intensity": 1.0,
            },
            {
                "type": "DIRECTIONAL",
                "direction": [0, 1, 0],
                "color": "blue",
                "intensity": 0.5,
            },
        ]
        filename = self.write_scene(data)

        scene, _ = load_scene(filename, 400, 400)

        self.assertIsInstance(scene.lights[0], PointLight)
        self.assertIsInstance(scene.lights[1], DirectionalLight)

    def test_unknown_object_color_raises_value_error(self):
        data = self.base_scene()
        data["objects"][0]["color"] = "purple"
        filename = self.write_scene(data)

        with self.assertRaisesRegex(ValueError, "Unknown object color"):
            load_scene(filename, 400, 400)

    def test_unknown_light_type_raises_value_error(self):
        data = self.base_scene()
        data["lights"][0]["type"] = "UNKNOWN"
        filename = self.write_scene(data)

        with self.assertRaisesRegex(ValueError, "Unknown light type"):
            load_scene(filename, 400, 400)


if __name__ == "__main__":
    unittest.main()
