"""Non-mutating debug rendering for lane perception."""

import cv2
import numpy as np

from .models import PerceptionResult


def render_debug(image: np.ndarray, result: PerceptionResult) -> np.ndarray:
    """Return a BGR overlay containing ROI, boundaries, center and candidates."""
    if image.ndim != 3 or image.shape[2] != 3:
        raise ValueError("debug rendering requires a BGR image")
    output = image.copy()
    if result.roi_mask is not None:
        overlay = np.zeros_like(output)
        overlay[:, :, 1] = result.roi_mask
        output = cv2.addWeighted(output, 0.85, overlay, 0.15, 0)
    height = output.shape[0]
    for boundary, color in ((result.left_boundary, (255, 80, 0)), (result.right_boundary, (0, 165, 255))):
        if boundary is None:
            continue
        ys = np.linspace(height * 0.52, height - 1, 30)
        points = np.asarray([(int(boundary.x_at(float(y))), int(y)) for y in ys], dtype=np.int32)
        cv2.polylines(output, [points], False, color, 3)
    if result.lane_center_x is not None:
        cv2.line(output, (int(result.lane_center_x), int(height * 0.52)),
                 (int(result.lane_center_x), height - 1), (0, 255, 0), 2)
    for candidate in result.obstacle_candidates:
        x, y, w, h = candidate.bounding_box
        cv2.rectangle(output, (x, y), (x + w, y + h), (0, 0, 255), 2)
    return output
