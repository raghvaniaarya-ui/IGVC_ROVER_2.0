"""Region-of-interest masks for resolution-independent road perception."""

import cv2
import numpy as np

from .config import ROIConfig


class ROIMask:
    """Create and apply a polygon mask without mutating the source image."""

    def __init__(self, config: ROIConfig) -> None:
        self.config = config

    def mask(self, width: int, height: int) -> np.ndarray:
        result = np.zeros((height, width), dtype=np.uint8)
        polygon = np.asarray(self.config.pixels(width, height), dtype=np.int32)
        cv2.fillPoly(result, [polygon], 255)
        return result

    def apply(self, image: np.ndarray) -> np.ndarray:
        if image.ndim not in {2, 3} or image.shape[0] < 2 or image.shape[1] < 2:
            raise ValueError("ROI input must be a nonempty 2D or 3D image")
        mask = self.mask(image.shape[1], image.shape[0])
        return cv2.bitwise_and(image, image, mask=mask)
