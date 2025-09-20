from dataclasses import dataclass
import numpy as np


@dataclass
class Camera:
    pos: np.ndarray
    FOV: int
    speed: float
