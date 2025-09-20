import numpy as np
import pygame as pg


NEAR = 0.01  # near clipping plane


class Cube:
    def __init__(self, vertexes3D):
        self.vertexes3D: np.ndarray = vertexes3D  # global coordinates
        self.vertexes_cam: np.ndarray
        self.vertexes2D: list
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

    def _project(self, vertex_cam, camera, SCREEN_CENTRE_X, SCREEN_CENTRE_Y):
        """Takes a vector to the camera and screen info to calcualte vertices on the Near Plane"""
        # vertex is closer to the camera than the Near Plane, then don't draw it
        if vertex_cam[2] < NEAR:
            return None

        screen_x = SCREEN_CENTRE_X + (vertex_cam[0] * camera.FOV) / (vertex_cam[2])
        screen_y = SCREEN_CENTRE_Y - (vertex_cam[1] * camera.FOV) / (vertex_cam[2])

        return int(screen_x), int(screen_y)  # Pygame wants integers for drawing

    def _update(self, camera, SCREEN_CENTRE_X, SCREEN_CENTRE_Y):
        """Update camera-space vertices and project them to 2d space coordinates"""
        self.vertexes_cam = self.vertexes3D - camera.pos
        self.vertexes2D = [
            self._project(vertex, camera, SCREEN_CENTRE_X, SCREEN_CENTRE_Y)
            for vertex in self.vertexes_cam
        ]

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

    def _draw_edges(self, camera, SCREEN, SCREEN_CENTRE_X, SCREEN_CENTRE_Y):
        for start_idx, end_idx in self.edges:
            v0 = self.vertexes_cam[start_idx]
            v1 = self.vertexes_cam[end_idx]

            # check if vertices are in front of camera
            if v0[2] >= NEAR and v1[2] >= NEAR:
                pg.draw.line(
                    SCREEN,
                    (255, 255, 255),
                    tuple(self.vertexes2D[start_idx]),
                    tuple(self.vertexes2D[end_idx]),
                    2,
                )
                continue

            # check if both vertices are fully behind camera -> skip entirely
            if v0[2] < NEAR and v1[2] < NEAR:
                continue

            # compute partial clipping - linearly interpolate intersection with Near Plane
            if v0[2] < NEAR:
                t = (NEAR - v0[2]) / (v1[2] - v0[2])
                v0_clip = v0 + t * (v1 - v0)
                start = self._project(v0_clip, camera, SCREEN_CENTRE_X, SCREEN_CENTRE_Y)
                end = self.vertexes2D[end_idx]
            else:
                t = (NEAR - v1[2]) / (v0[2] - v1[2])
                v1_clip = v1 + t * (v0 - v1)
                start = self.vertexes2D[start_idx]
                end = self._project(v1_clip, camera, SCREEN_CENTRE_X, SCREEN_CENTRE_Y)

            if start and end:
                pg.draw.line(
                    SCREEN,
                    (255, 255, 255),
                    tuple(start),
                    tuple(end),
                    2,
                )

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
            v0 = self.vertexes_cam[face[0]]
            v1 = self.vertexes_cam[face[1]]
            v2 = self.vertexes_cam[face[2]]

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

    def _draw_faces(self, camera, SCREEN, SCREEN_CENTRE_X, SCREEN_CENTRE_Y, faces):
        for face, colour in faces:
            v_cam = [self.vertexes_cam[idx] for idx in face]
            v_proj = [self.vertexes2D[idx] for idx in face]
            behind = [i for i, v in enumerate(v_cam) if v[2] < NEAR]

            # none of the vertices of the face are behind Near Plane. Draw normally
            if len(behind) == 0:
                v_proj = [list(v) for v in v_proj]
                pg.draw.polygon(SCREEN, colour, v_proj)
                continue
            # all vertices are behind the Near Plane. Skip entirely
            elif len(behind) == len(face):
                continue

            # if we reach this point, some of the vertices are closer to the camera than the Near Plane. We must build a clipped polygon
            clipped_poly = []
            for i in range(len(face)):
                curr = v_cam[i]
                next_i = (i + 1) % len(face)
                nxt = v_cam[next_i]

                # current vertex is in front of Near Plane
                if curr[2] >= NEAR:
                    clipped_poly.append(v_proj[i])

                # if edge crosses Near Plane, compute intersection
                if (curr[2] <= NEAR < nxt[2]) or (curr[2] > NEAR <= nxt[2]):
                    t = (NEAR - curr[2]) / (nxt[2] - curr[2])
                    intersect = curr + t * (nxt - curr)
                    clipped_poly.append(
                        self._project(
                            intersect, camera, SCREEN_CENTRE_X, SCREEN_CENTRE_Y
                        )
                    )

            clipped_poly = [p for p in clipped_poly if p is not None]
            if len(clipped_poly) >= 3:
                pg.draw.polygon(SCREEN, colour, clipped_poly)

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
        self._draw_faces(camera, SCREEN, SCREEN_CENTRE_X, SCREEN_CENTRE_Y, faces)

        if show_vertexes:
            self._draw_vertexes(SCREEN)
        if show_edges:
            self._draw_edges(camera, SCREEN, SCREEN_CENTRE_X, SCREEN_CENTRE_Y)
