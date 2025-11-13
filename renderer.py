import numpy as np
import pygame
from utils import find_normal

PLANES = [
    (1, 0, 0, 1),  # left
    (-1, 0, 0, 1),  # right
    (0, 1, 0, 1),  # bottom
    (0, -1, 0, 1),  # top
    (0, 0, 1, 1),  # near
    (0, 0, -1, 1),  # far
]


def _find_clip_space(vertex, camera):
    # convert points from world space to camera space
    vector_to_camera: np.ndarray = vertex - camera.pos
    # append w value. points must have homogenous 4D coordinates for matrix multiplication
    vector_to_camera = np.append(vector_to_camera, 1.0)

    # multiply point by perspective matrix
    vertex_clip_space = camera.perspective_matrix @ vector_to_camera
    return vertex_clip_space


def _clip_triangle_against_frustum(verticies):
    def intersect(v1, v2, plane):
        p1 = np.dot(plane, v1)
        p2 = np.dot(plane, v2)
        t = p1 / (p1 - p2)
        return v1 + t * (v2 - v1)

    def inside(v, plane):
        return np.dot(plane, v) >= 0

    output_verticies = verticies
    for plane in PLANES:
        input_verticies = output_verticies
        output_verticies = []

        if not input_verticies:
            break  # All vertices are outside the frustum

        for i in range(len(input_verticies)):
            v1 = input_verticies[i]
            v2 = input_verticies[
                (i + 1) % len(input_verticies)
            ]  # this wraps around, so the final item pairs with the first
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


def _project_vertex(vertex_clip_space, WIDTH, HEIGHT):
    ndc = vertex_clip_space[:3] / vertex_clip_space[3]  # perspective divide

    # check if z_ndc is inside near/far planes
    # testing reveals that 0.9 is where distance from camera == far plane
    if not (0 <= ndc[2] <= 0.9):
        return None

    # NDC to screen
    x = int((ndc[0] + 1) * 0.5 * WIDTH)
    y = int((1 - ndc[1]) * 0.5 * HEIGHT)
    return (x, y)


def _compute_lighting(normal, light_dir):
    intensity = np.dot(normal, -light_dir)  # cosine of angle
    return max(intensity, 0)  # clamp to [0,1]


def _draw_triangle(WINDOW, points2d, normal, light_dir):
    intensity = _compute_lighting(normal, light_dir)
    ambient = 0.2
    intensity = ambient + (1 - ambient) * intensity
    colour = tuple(int(c * intensity) for c in (255, 0, 0))

    pygame.draw.polygon(WINDOW, colour, points2d)


def render_triangle(triangle, camera, WIDTH, HEIGHT, WINDOW, light_source):
    vertices_clip_space = []

    for vertex in triangle:
        vertices_clip_space.append(_find_clip_space(vertex, camera))

    # determine polygon clipping in clip space
    vertices_clipped = _clip_triangle_against_frustum(vertices_clip_space)

    if vertices_clipped:
        points2d = []
        for vertex in vertices_clipped:
            point = _project_vertex(vertex, WIDTH, HEIGHT)
            if point is not None:
                points2d.append(point)
        if len(points2d) >= 3:
            light_dir = light_source - triangle[0]
            light_dir /= np.linalg.norm(light_dir)
            normal = find_normal(triangle)
            _draw_triangle(WINDOW, points2d, normal, light_dir)
