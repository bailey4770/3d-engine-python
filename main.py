import pygame
import sys
from camera import Camera
from renderer import render_triangle
import numpy as np
from dataclasses import dataclass


@dataclass
class Mesh:
    vertices: np.ndarray
    faces: np.ndarray


pygame.init()

WIDTH = 800
HEIGHT = 600
ASPECT_RATIO = HEIGHT / WIDTH
WINDOW = pygame.display.set_mode((WIDTH, HEIGHT))

camera = Camera(
    pos=np.array((0.0, 0.0, -5.0)),
    fov=1.6,  # in radians, roughly 90 degrees
    near_plane=0.1,
    far_plane=50,
    aspect_ratio=ASPECT_RATIO,
)
light_source = np.array((0.0, 20.0, 0.0))

cubes = []
vertices = np.array(
    [
        [1.0, 0.0, 1.0],
        [6.0, 0.0, 1.0],
        [6.0, 5.0, 1.0],
        [1.0, 5.0, 1.0],
        [1.0, 0.0, 6.0],
        [6.0, 0.0, 6.0],
        [6.0, 5.0, 6.0],
        [1.0, 5.0, 6.0],
    ],
    dtype=np.float32,
)
faces = np.array(
    [
        [0, 1, 2],
        [0, 2, 3],
        [5, 4, 7],
        [5, 7, 6],
        [1, 5, 6],
        [1, 6, 2],
        [4, 0, 3],
        [4, 3, 7],
        [3, 2, 6],
        [3, 6, 7],
        [4, 5, 1],
        [4, 1, 0],
    ],
    dtype=np.int32,
)
cubes.append(Mesh(vertices, faces))


def back_culling(triangle, camera):
    v0, v1, v2 = triangle
    to_camera = v0 - camera.pos

    normal = np.cross(v2 - v0, v1 - v0)
    dot = np.dot(normal, to_camera)

    if dot < 0:
        return True  # Triangle is facing the camera
    else:
        return False


running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()
    camera.movement_controls(keys)

    WINDOW.fill((0, 0, 0))

    for cube in cubes:
        for f in cube.faces:
            v0, v1, v2 = [cube.vertices[i] for i in f]
            if back_culling((v0, v1, v2), camera):
                render_triangle(
                    (v0, v1, v2), camera, WIDTH, HEIGHT, WINDOW, light_source
                )

    # print("Triangle 1 dot product: ", np.dot(triangles[1].vertices[0], light_source))
    # print("Triangle 2 dot product: ", np.dot(triangles[2].vertices[0], light_source))

    pygame.display.flip()

pygame.quit()
sys.exit()
