from dataclasses import dataclass
import numpy as np


@dataclass
class Triangle:
    a: np.ndarray  # Vertex A of the triangle
    b: np.ndarray  # Vertex B of the triangle
    c: np.ndarray  # Vertex C of the triangle

    def __post_init__(self):
        assert self.a.shape == (3,), "Vertex A must be a 3D vector"
        assert self.b.shape == (3,), "Vertex B must be a 3D vector"
        assert self.c.shape == (3,), "Vertex C must be a 3D vector"
        self.vertices: np.ndarray = np.array((self.a, self.b, self.c))
