import math

import pygame

from raytracer import Camera
from vector import Vec3


DEFAULT_MOVE_SPEED = 2.5
MOUSE_SENSITIVITY = 0.0025


def rotate_vector(vector, axis, angle):
    axis = axis.unit()
    cosine = math.cos(angle)
    sine = math.sin(angle)

    return (
        vector.smul(cosine)
        .add(axis.cross(vector).smul(sine))
        .add(axis.smul(axis.dot(vector) * (1.0 - cosine)))
    )


class CameraController:
    def update(self, camera, keys, delta_time, mouse_delta=(0, 0)):
        direction = camera.direction.copy()
        up = camera.up.copy()

        mouse_dx, mouse_dy = mouse_delta
        yaw = mouse_dx * MOUSE_SENSITIVITY

        if yaw:
            world_up = Vec3(0.0, 1.0, 0.0)
            direction = rotate_vector(direction, world_up, yaw)
            up = rotate_vector(up, world_up, yaw)

        pitch_input = -mouse_dy * MOUSE_SENSITIVITY

        if pitch_input:
            forward = direction.smul(-1).unit()
            current_pitch = math.asin(max(-1.0, min(1.0, forward.y)))
            target_pitch = max(
                math.radians(-89.0),
                min(math.radians(89.0), current_pitch + pitch_input),
            )
            pitch = target_pitch - current_pitch

            if pitch:
                pitch_right = forward.cross(up).unit()
                direction = rotate_vector(direction, pitch_right, pitch)
                up = rotate_vector(up, pitch_right, pitch)

        forward = direction.smul(-1).unit()
        right = direction.cross(up).unit()
        world_up = Vec3(0.0, 1.0, 0.0)

        movement = Vec3(0.0, 0.0, 0.0)
        if pygame.K_w in keys:
            movement = movement.add(forward)
        if pygame.K_s in keys:
            movement = movement.sub(forward)
        if pygame.K_d in keys:
            movement = movement.add(right)
        if pygame.K_a in keys:
            movement = movement.sub(right)
        if pygame.K_SPACE in keys:
            movement = movement.add(world_up)
        if pygame.K_LCTRL in keys or pygame.K_RCTRL in keys:
            movement = movement.sub(world_up)

        moving = bool(yaw or pitch_input or movement.length() > 0.0)
        position = camera.position.copy()

        if movement.length() > 0.0:
            position = position.add(
                movement.unit().smul(DEFAULT_MOVE_SPEED * delta_time)
            )

        if not moving:
            return camera, False

        return Camera(
            position=position,
            direction=direction.unit(),
            up=up.unit(),
            fov=camera.fov,
            aspect_ratio=camera.aspect_ratio,
        ), True
