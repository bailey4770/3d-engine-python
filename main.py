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

PLANES = [
    (1, 0, 0, 1),  # left
    (-1, 0, 0, 1),  # right
    (0, 1, 0, 1),  # bottom
    (0, -1, 0, 1),  # top
    (0, 0, 1, 1),  # near
    (0, 0, -1, 1),  # far
]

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


def find_clip_space(vertex, camera):
    # convert points from world space to camera space
    vector_to_camera: np.ndarray = vertex - camera.pos
    # append w value. points must have homogenous 4D coordinates for matrix multiplication
    vector_to_camera = np.append(vector_to_camera, 1.0)

    # multiply point by perspective matrix
    vertex_clip_space = camera.perspective_matrix @ vector_to_camera
    return vertex_clip_space


def clip_triangle_against_frustum(verticies):
    def intersect(v1, v2, plane):
        A, B, C, D = plane

        def p(v):
            return A * v[0] + B * v[1] + C * v[2] + D * v[3]

        p1 = p(v1)
        p2 = p(v2)
        t = p1 / (p1 - p2)
        return v1 + t * (v2 - v1)

    def inside(v, plane):
        A, B, C, D = plane
        return (A * v[0] + B * v[1] + C * v[2] + D * v[3]) >= 0

    output_verticies = verticies
    for plane in PLANES:
        input_verticies = output_verticies
        output_verticies = []

        if not input_verticies:
            break  # All vertices are outside the frustum

        for i in range(len(input_verticies)):
            v1 = input_verticies[i]
            v2 = input_verticies[(i + 1) % len(input_verticies)]
            v1_inside = inside(v1, plane)
            v2_inside = inside(v2, plane)

            if v1_inside and v2_inside:
                output_verticies.append(v2)
            elif v1_inside and not v2_inside:
                output_verticies.append(intersect(v1, v2, plane))
            elif not v1_inside and v2_inside:
                output_verticies.append(intersect(v1, v2, plane))
                output_verticies.append(v2)
            # if both are outside, do nothing

    return output_verticies


def project_vertex(vertex_clip_space, camera):
    ndc = vertex_clip_space[:3] / vertex_clip_space[3]  # divide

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
    verticies_clip_space = []

    for vertex in triangle1.vertices:
        verticies_clip_space.append(find_clip_space(vertex, camera))

    # determine polygon clipping in clip space
    verticies_clipped = clip_triangle_against_frustum(verticies_clip_space)

    if verticies_clipped:
        points2d = []
        for vertex in verticies_clipped:
            point = project_vertex(vertex, camera)
            if point is not None:
                points2d.append(point)
        if len(points2d) >= 3:
            pygame.draw.polygon(WINDOW, (255, 0, 0), points2d)

    pygame.display.flip()

pygame.quit()
sys.exit()
