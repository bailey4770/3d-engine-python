import pygame
import sys
from camera import Camera
from renderer import render_triangle
import numpy as np
from dataclasses import dataclass


"""
Right-handed coordinate system
all coordinates are written in (x, y, z) format
"""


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


icospheres = []

a = 0.525731112119134
golden_ratio = 1.618033988749
c = a * golden_ratio
size_factor = 10
a *= size_factor
c *= size_factor
centre = [10.0, 10.0, 10.0]
ico_vertices = np.array(
    [
        [-c, -a, 0.0],
        [c, -a, 0.0],
        [c, a, 0.0],
        [-c, a, 0.0],  # front
        [0.0, -c, -a],
        [0.0, c, -a],
        [0.0, c, a],
        [0.0, -c, a],  # right
        [-a, 0.0, -c],
        [-a, 0.0, c],
        [a, 0.0, c],
        [a, 0.0, -c],  # top
    ]
)
ico_vertices += centre
# faces correctly drawn. do not alter order of vertices, this is important for back culling. order of faces is irrelevant
ico_faces = np.array(
    [
        [10, 9, 6],
        [9, 10, 7],
        [1, 7, 10],
        [2, 1, 10],
        [10, 6, 2],
        [7, 0, 9],
        [0, 3, 9],
        [3, 6, 9],
        [3, 5, 6],
        [2, 6, 5],
        [0, 7, 4],
        [1, 4, 7],
        [11, 4, 1],
        [11, 8, 4],
        [8, 11, 5],
        [11, 2, 5],
        [0, 4, 8],
        [0, 8, 3],
        [8, 5, 3],
        [1, 2, 11],
    ]
)

icospheres.append(Mesh(ico_vertices, ico_faces))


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
    for icosphere in icospheres:
        for f in icosphere.faces:
            v0, v1, v2 = [icosphere.vertices[i] for i in f]
            if back_culling((v0, v1, v2), camera):
                render_triangle(
                    (v0, v1, v2), camera, WIDTH, HEIGHT, WINDOW, light_source
                )

    pygame.display.flip()

pygame.quit()
sys.exit()
