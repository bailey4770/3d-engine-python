import pygame
import sys
from camera import Camera
from objects import Triangle
import numpy as np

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
triangle1 = Triangle(
    np.array((2.0, 4.0, 2.0)), np.array((4.0, 2.0, 2.0)), np.array((2.0, 2.0, 4.0))
)


def project_vertex(vertex, camera):
    # convert points from world space to camera space
    vector_to_camera: np.ndarray = vertex - camera.pos
    # append w value. points must have homogenous 4D coordinates for matrix multiplication
    vector_to_camera = np.append(vector_to_camera, 1.0)

    # multiply point by perspective matrix
    vertex_clip_space = camera.perspective_matrix @ vector_to_camera

    # check object is inside near/far planes
    if not (camera.near_plane <= vertex_clip_space[3] <= camera.far_plane):
        return None  # outside viewing frustum

    ndc = vertex_clip_space[:3] / vertex_clip_space[3]  # divide
    # Frustum clipping: Only draw if inside NDC cube
    if not (-1 <= ndc[0] <= 1 and -1 <= ndc[1] <= 1 and -1 <= ndc[2] <= 1):
        return None

    # NDC to screen
    x = int((ndc[0] + 1) * 0.5 * WIDTH)
    y = int((1 - ndc[1]) * 0.5 * HEIGHT)
    return (x, y)


running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()
    camera.movement_controls(keys)

    WINDOW.fill((0, 0, 0))
    points2d = []

    for vertex in [triangle1.a, triangle1.b, triangle1.c]:
        point = project_vertex(vertex, camera)
        if point is not None:
            points2d.append(point)

    if len(points2d) == 3:
        pygame.draw.polygon(WINDOW, (255, 0, 0), points2d)

    pygame.display.flip()

pygame.quit()
sys.exit()
