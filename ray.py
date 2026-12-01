from dataclasses import dataclass, field

from vector import Vec3


@dataclass
class Ray:
    starting_position: Vec3
    direction: Vec3


@dataclass
class HitInfo:
    intersection: Vec3 = field(default_factory=lambda: Vec3(0, 0, 0))
    normal: Vec3 = field(default_factory=lambda: Vec3(0, 0, 0))
    distance: float = 0.0
