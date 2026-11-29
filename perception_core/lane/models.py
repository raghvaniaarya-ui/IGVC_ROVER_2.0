"""Typed observational outputs for Phase 03 lane perception."""

from dataclasses import dataclass, field, replace
from enum import Enum
from typing import Any

import numpy as np


class TrackingStatus(str, Enum):
    DETECTED = "DETECTED"
    SMOOTHED = "SMOOTHED"
    PREDICTED = "PREDICTED"
    LOST = "LOST"
    INVALID = "INVALID"


@dataclass(frozen=True)
class LaneBoundary:
    side: str
    polynomial_x_by_y: tuple[float, float, float]
    points: tuple[tuple[float, float], ...]
    confidence: float

    def __post_init__(self) -> None:
        if self.side not in {"left", "right"} or len(self.polynomial_x_by_y) != 3 or len(self.points) < 2:
            raise ValueError("invalid lane boundary")
        if not 0 <= self.confidence <= 1:
            raise ValueError("boundary confidence must be within 0..1")

    def x_at(self, y: float) -> float:
        a, b, c = self.polynomial_x_by_y
        return a * y * y + b * y + c


@dataclass(frozen=True)
class RoadFeatureCandidate:
    kind: str
    polygon: tuple[tuple[int, int], ...]
    confidence: float
    reason: str = ""


@dataclass(frozen=True)
class ObstacleCandidate:
    bounding_box: tuple[int, int, int, int]
    area_pixels: float
    confidence: float
    source: str = "classical_candidate"


@dataclass(frozen=True)
class PerceptionResult:
    frame_id: str
    source_id: str
    sequence: int | None
    acquisition_timestamp_ns: int | None
    timestamp_domain: str | None
    image_size: tuple[int, int]
    left_boundary: LaneBoundary | None
    right_boundary: LaneBoundary | None
    lane_center_x: float | None
    lane_width_pixels: float | None
    curvature_pixels: float | None
    confidence: float
    tracking_status: TrackingStatus
    road_features: tuple[RoadFeatureCandidate, ...] = ()
    obstacle_candidates: tuple[ObstacleCandidate, ...] = ()
    processing_duration_ms: float = 0.0
    valid: bool = True
    reason: str = ""
    roi_mask: np.ndarray | None = field(default=None, repr=False, compare=False)
    lane_mask: np.ndarray | None = field(default=None, repr=False, compare=False)

    def __post_init__(self) -> None:
        if self.image_size[0] < 1 or self.image_size[1] < 1:
            raise ValueError("image_size must be positive")
        if not 0 <= self.confidence <= 1:
            raise ValueError("perception confidence must be within 0..1")
        if self.lane_center_x is not None and not np.isfinite(self.lane_center_x):
            raise ValueError("lane center must be finite")

    @property
    def has_lane(self) -> bool:
        return self.left_boundary is not None or self.right_boundary is not None

    def with_tracking(self, status: TrackingStatus, **changes: Any) -> "PerceptionResult":
        return replace(self, tracking_status=status, **changes)
