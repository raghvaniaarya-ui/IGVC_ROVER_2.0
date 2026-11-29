"""Deterministic, ROS-independent Phase 02 image preprocessing pipeline."""

from dataclasses import dataclass
import logging
import time
from typing import Any

import cv2
import numpy as np

from ..contracts import ImageFrame, valid_image
from .calibration import CameraCalibration, PerspectiveTransform, undistort
from .config import PreprocessingConfig

LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class ProcessedFrame:
    """Pipeline output with image derivatives and preserved source metadata."""

    image: np.ndarray
    gray: np.ndarray
    edges: np.ndarray
    threshold: np.ndarray | None
    contours: tuple[np.ndarray, ...]
    metadata: dict[str, Any]
    original_shape: tuple[int, int]
    coordinate_scale: tuple[float, float]
    perspective_matrix: np.ndarray | None = None

    def __post_init__(self) -> None:
        if self.image.size == 0 or self.gray.ndim != 2 or self.edges.ndim != 2:
            raise ValueError("ProcessedFrame contains an invalid image derivative")
        object.__setattr__(self, "metadata", dict(self.metadata))


def _as_bgr(frame: ImageFrame | np.ndarray) -> tuple[np.ndarray, dict[str, Any]]:
    if isinstance(frame, ImageFrame):
        return frame.image.copy(), frame.metadata()
    if not valid_image(frame):
        raise ValueError("input must be an ImageFrame or uint8 BGR image")
    return frame.copy(), {"schema_version": 1, "source_id": "array:synthetic", "evidence_class": "MOCK",
                          "frame_id": "camera_optical_frame", "encoding": "bgr8", "motor_output": "DISABLED"}


class ImagePreprocessor:
    """Apply configured operations in a fixed, testable order."""

    def __init__(self, config: PreprocessingConfig | None = None,
                 calibration: CameraCalibration | None = None,
                 perspective: PerspectiveTransform | None = None) -> None:
        self.config = config or PreprocessingConfig()
        self.calibration = calibration
        self.perspective = perspective

    def process(self, frame: ImageFrame | np.ndarray) -> ProcessedFrame:
        started = time.perf_counter_ns()
        source, metadata = _as_bgr(frame)
        original_shape = (source.shape[1], source.shape[0])
        if self.calibration is not None:
            source = undistort(source, self.calibration)
            metadata["calibration_id"] = self.calibration.calibration_id
        perspective_matrix = None
        if self.perspective is not None:
            output_size = self.config.resize or original_shape
            source = self.perspective.apply(source, output_size)
            perspective_matrix = self.perspective.matrix
        elif self.config.resize is not None:
            source = cv2.resize(source, self.config.resize, interpolation=cv2.INTER_AREA)
        scale = (source.shape[1] / original_shape[0], source.shape[0] / original_shape[1])
        if self.config.normalize:
            source = cv2.normalize(source, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        space = self.config.color_space.upper()
        if space == "RGB":
            image = cv2.cvtColor(source, cv2.COLOR_BGR2RGB)
        elif space == "GRAY":
            image = cv2.cvtColor(source, cv2.COLOR_BGR2GRAY)
        elif space == "HSV":
            image = cv2.cvtColor(source, cv2.COLOR_BGR2HSV)
        else:
            image = source
        bgr = source if source.ndim == 3 else cv2.cvtColor(source, cv2.COLOR_GRAY2BGR)
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, self.config.blur_kernel, self.config.blur_sigma)
        edges = cv2.Canny(blurred, self.config.canny_low, self.config.canny_high)
        threshold = self._threshold(blurred)
        contours: tuple[np.ndarray, ...] = ()
        if threshold is not None:
            retrieval = {"external": cv2.RETR_EXTERNAL, "list": cv2.RETR_LIST,
                         "tree": cv2.RETR_TREE, "ccomp": cv2.RETR_CCOMP}[self.config.contour_retrieval]
            approximation = cv2.CHAIN_APPROX_SIMPLE if self.config.contour_approximation == "simple" else cv2.CHAIN_APPROX_NONE
            found, _ = cv2.findContours(threshold, retrieval, approximation)
            contours = tuple(found)
        metadata.update({"processing": "phase02", "processing_color_space": space,
                         "processing_duration_ms": (time.perf_counter_ns() - started) / 1e6,
                         "processed_width": source.shape[1], "processed_height": source.shape[0],
                         "coordinate_scale_xy": scale, "motor_output": "DISABLED"})
        LOGGER.debug("processed frame source=%s sequence=%s duration_ms=%.3f",
                     metadata.get("source_id"), metadata.get("sequence"), metadata["processing_duration_ms"])
        return ProcessedFrame(image, gray, edges, threshold, contours, metadata, original_shape, scale, perspective_matrix)

    def _threshold(self, blurred: np.ndarray) -> np.ndarray | None:
        mode = self.config.threshold_mode
        if mode == "none":
            return None
        if mode == "otsu":
            _, result = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            return result
        if mode == "adaptive":
            return cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                         cv2.THRESH_BINARY, self.config.adaptive_block_size, self.config.adaptive_c)
        _, result = cv2.threshold(blurred, self.config.threshold_value, 255, cv2.THRESH_BINARY)
        return result
