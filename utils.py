import numpy as np


def find_normal(tri):
    v0, v1, v2 = tri
    edge1 = v1 - v0
    edge2 = v2 - v0

    # cross product to get the normal
    normal = np.cross(edge1, edge2)
    return normal / np.linalg.norm(normal)
