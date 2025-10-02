from dataclasses import dataclass, field
import numpy as np
import pygame
from math import tan


@dataclass
class Camera:
    pos: np.ndarray  # Camera position in 3D space
    fov: float  # Field of view in degrees
    near_plane: float  # Near clipping plane
    far_plane: float  # Far clipping plane
    aspect_ratio: float  # Aspect ratio

    movement_speed: float = 0.03  # Movement speed
    perspective_matrix: np.ndarray = field(init=False)

    def __post_init__(self):
        self.perspective_matrix = self._generate_perspective_matrix(self.aspect_ratio)

    def _generate_perspective_matrix(self, aspect_ratio: float) -> np.ndarray:
        fov_scaling_factor = 1 / tan(self.fov / 2)
        perspective_scaling_factor = (
            self.far_plane / (self.far_plane - self.near_plane)
            - (self.far_plane / (self.far_plane - self.near_plane)) * self.near_plane
        )
        return np.array(
            [
                [aspect_ratio * fov_scaling_factor, 0, 0, 0],
                [0, fov_scaling_factor, 0, 0],
                [
                    0,
                    0,
                    perspective_scaling_factor,
                    -perspective_scaling_factor * self.near_plane,
                ],
                [0, 0, 1, 0],
            ]
        )

    def movement_controls(self, keys):
        if keys[pygame.K_w]:
            self.pos[2] += self.movement_speed  # Move forward
        if keys[pygame.K_s]:
            self.pos[2] -= self.movement_speed  # Move backward
        if keys[pygame.K_a]:
            self.pos[0] -= self.movement_speed  # Move left
        if keys[pygame.K_d]:
            self.pos[0] += self.movement_speed  # Move right
        if keys[pygame.K_LSHIFT]:
            self.pos[1] -= self.movement_speed  # Move down
        if keys[pygame.K_SPACE]:
            self.pos[1] += self.movement_speed  # Move up
