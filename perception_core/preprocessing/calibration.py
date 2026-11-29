"""Explicit camera calibration and perspective transforms."""

from dataclasses import dataclass
from typing import Any

import cv2
import numpy as np


class CalibrationError(ValueError):
    """Raised when calibration data cannot be used safely."""


@dataclass(frozen=True)
class CameraCalibration:
    """Intrinsic calibration with explicit image size and validity."""

    calibration_id: str
    image_size: tuple[int, int]
    camera_matrix: np.ndarray
    distortion_coefficients: np.ndarray
    distortion_model: str = "plumb_bob"
    valid: bool = True

    def __post_init__(self) -> None:
        if (not isinstance(self.image_size, (tuple, list)) or len(self.image_size) != 2
                or any(type(value) is not int or value < 1 for value in self.image_size)):
            raise CalibrationError("image_size must contain two positive integers")
        width, height = self.image_size
        matrix = np.asarray(self.camera_matrix, dtype=np.float64)
        distortion = np.asarray(self.distortion_coefficients, dtype=np.float64)
        if not isinstance(self.calibration_id, str) or not self.calibration_id or matrix.shape != (3, 3):
            raise CalibrationError("calibration id, image size and 3x3 camera matrix are required")
        if distortion.size not in {4, 5, 8, 12, 14}:
            raise CalibrationError("unsupported distortion coefficient count")
        if not np.isfinite(matrix).all() or not np.isfinite(distortion).all():
            raise CalibrationError("calibration values must be finite")
        object.__setattr__(self, "camera_matrix", matrix)
        object.__setattr__(self, "distortion_coefficients", distortion.reshape(-1, 1))

    @classmethod
    def from_mapping(cls, data: dict[str, Any]) -> "CameraCalibration":
        required = {"calibration_id", "image_size", "camera_matrix", "distortion_coefficients"}
        missing = required - set(data)
        if missing:
            raise CalibrationError(f"missing calibration fields: {sorted(missing)}")
        return cls(**data)

    @classmethod
    def identity(cls, width: int, height: int, calibration_id: str = "identity") -> "CameraCalibration":
        """Return an explicit no-distortion calibration for synthetic tests only."""
        focal = float(max(width, height))
        return cls(calibration_id, (width, height), np.array([[focal, 0, width / 2],
                                                               [0, focal, height / 2],
                                                               [0, 0, 1]], dtype=np.float64),
                   np.zeros(5, dtype=np.float64))


def undistort(image: np.ndarray, calibration: CameraCalibration) -> np.ndarray:
    """Undistort an image after checking that its size matches calibration."""
    if image.ndim not in {2, 3} or image.shape[1::-1] != calibration.image_size:
        raise CalibrationError("image size does not match calibration image_size")
    if not calibration.valid:
        raise CalibrationError("calibration is marked invalid")
    return cv2.undistort(image, calibration.camera_matrix, calibration.distortion_coefficients)


@dataclass(frozen=True)
class PerspectiveTransform:
    """Validated pixel-coordinate mapping from four source to four destination points."""

    source_points: np.ndarray
    destination_points: np.ndarray

    def __post_init__(self) -> None:
        src = np.asarray(self.source_points, dtype=np.float32)
        dst = np.asarray(self.destination_points, dtype=np.float32)
        if src.shape != (4, 2) or dst.shape != (4, 2) or not np.isfinite(src).all() or not np.isfinite(dst).all():
            raise CalibrationError("perspective points must be finite arrays shaped (4, 2)")
        matrix = cv2.getPerspectiveTransform(src, dst)
        if abs(float(np.linalg.det(matrix))) < 1e-9:
            raise CalibrationError("perspective points produce a singular transform")
        object.__setattr__(self, "source_points", src)
        object.__setattr__(self, "destination_points", dst)

    @property
    def matrix(self) -> np.ndarray:
        return cv2.getPerspectiveTransform(self.source_points, self.destination_points)

    def apply(self, image: np.ndarray, output_size: tuple[int, int]) -> np.ndarray:
        width, height = output_size
        if width < 1 or height < 1:
            raise CalibrationError("perspective output size must be positive")
        return cv2.warpPerspective(image, self.matrix, (width, height))
