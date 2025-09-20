import numpy as np
import pygame as pg


NEAR = 0.01  # near clipping plane


class Cube:
    def __init__(self, vertexes3D):
        self.vertexes3D: np.ndarray = vertexes3D  # global coordinates
        self.vertexes2D: np.ndarray
        self.edges: np.ndarray = np.array(
            [
                # front square
                [0, 1],
                [1, 3],
                [3, 2],
                [2, 0],
                # back square
                [4, 5],
                [5, 7],
                [7, 6],
                [6, 4],
                # horizontal edges connecting
                [0, 4],
                [1, 5],
                [2, 6],
                [3, 7],
                [3, 7],
            ],
            dtype=int,
        )
        self.faces: np.ndarray = np.array(
            [
                [0, 1, 3, 2],  # front
                [4, 0, 2, 6],  # left
                [4, 5, 1, 0],  # bottom
                [5, 4, 6, 7],  # back
                [1, 5, 7, 3],  # right
                [2, 3, 7, 6],  # top
            ]
        )

    def _project(self, vertex3D, camera, SCREEN_CENTRE_X, SCREEN_CENTRE_Y):
        """Takes a vector to the camera and screen info to calcualte vertices on the Near Plane"""
        # vertex is closer to the camera than the Near Plane, then don't draw it
        cam_space: np.ndarray = vertex3D - camera.pos
        cam_x, cam_y, cam_z = cam_space

        if cam_z < NEAR:
            return None

        screen_x = SCREEN_CENTRE_X + ((cam_x * camera.FOV) / (cam_z))
        screen_y = SCREEN_CENTRE_Y - ((cam_y * camera.FOV) / (cam_z))

        return int(screen_x), int(screen_y)  # Pygame wants integers for drawing

    def _update(self, camera, SCREEN_CENTRE_X, SCREEN_CENTRE_Y):
        projected = [
            self._project(vertex, camera, SCREEN_CENTRE_X, SCREEN_CENTRE_Y)
            for vertex in self.vertexes3D
        ]
        self.vertexes2D = np.array([p for p in projected if p is not None])

    def _draw_vertexes(self, SCREEN):
        font = pg.font.SysFont(None, 24)
        for idx, point in enumerate(self.vertexes2D):
            if point is None:
                continue
            pg.draw.circle(SCREEN, (255, 255, 255), point, radius=3)

            # create text surface with vertex index
            label = font.render(str(idx), True, (255, 0, 0))
            # offset the label slightly so it doesn’t overlap the point
            SCREEN.blit(label, (point[0] + 5, point[1] - 5))

    def _draw_edges(self, SCREEN):
        start_vertexes = self.vertexes2D[self.edges[:, 0]]
        end_vertexes = self.vertexes2D[self.edges[:, 1]]

        for start, end in zip(start_vertexes, end_vertexes):
            pg.draw.line(SCREEN, (255, 255, 255), start, end, 2)

    def _shading(self, camera, v0, normal, light_source):
        to_light = light_source - v0

        # alter brightness based on angle to light source
        distance = np.linalg.norm(to_light)
        to_light = to_light / distance
        intensity = np.dot(normal, to_light)

        # alter again based on distance to light_source
        k = 0.01
        attenuation = 1.0 / (1.0 + k * distance**2)
        intensity *= attenuation

        # clamp intensity so always visible and apply to colour
        intensity = max(0.1, intensity)
        base_color = np.array([0, 255, 0])
        shaded_colour = (base_color * intensity).astype(int)

        return shaded_colour

    def _back_culling(self, camera, light_source):
        faces = []

        for face in self.faces:
            v0 = self.vertexes3D[face[0]]
            v1 = self.vertexes3D[face[1]]
            v2 = self.vertexes3D[face[2]]

            edge1 = v1 - v0
            edge2 = v2 - v0

            # normal of face is found with cross product of two of its edges
            normal = np.cross(edge2, edge1)
            # Normalise vector by dividing each element by total length
            normal = normal / np.linalg.norm(normal)

            # compare normal and to_camera vectors
            dot = np.dot(normal, v0)

            # face is visible to camera
            if 0 < dot:
                shaded_colour = self._shading(camera, v0, normal, light_source)
                faces.append((face, shaded_colour))

        return faces

    def _draw_faces(self, SCREEN, faces):
        for face, colour in faces:
            vertextes = [list(self.vertexes2D[idx]) for idx in face]
            pg.draw.polygon(SCREEN, colour, vertextes)

    def render(
        self,
        SCREEN,
        camera,
        SCREEN_CENTRE_X,
        SCREEN_CENTRE_Y,
        light_source,
        show_edges,
        show_vertexes,
    ):
        self._update(camera, SCREEN_CENTRE_X, SCREEN_CENTRE_Y)
        faces = self._back_culling(camera, light_source)
        self._draw_faces(SCREEN, faces)
        if show_vertexes:
            self._draw_vertexes(SCREEN)
        if show_edges:
            self._draw_edges(SCREEN)
