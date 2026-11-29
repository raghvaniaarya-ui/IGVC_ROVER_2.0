"""Validated configuration for lane and road perception."""

from dataclasses import dataclass, field
from typing import Any


class LaneConfigurationError(ValueError):
    """Raised when lane-perception settings are invalid."""


def _pair(value: Any, name: str, *, integer: bool = False) -> tuple[float, float]:
    if not isinstance(value, (tuple, list)) or len(value) != 2:
        raise LaneConfigurationError(f"{name} must contain two values")
    if integer:
        if any(type(item) is not int for item in value):
            raise LaneConfigurationError(f"{name} must contain integers")
    elif any(not isinstance(item, (int, float)) or isinstance(item, bool) for item in value):
        raise LaneConfigurationError(f"{name} must contain numeric values")
    return float(value[0]), float(value[1])


@dataclass(frozen=True)
class ROIConfig:
    """A resolution-independent polygon in normalized image coordinates."""

    polygon: tuple[tuple[float, float], ...] = ((0.05, 1.0), (0.35, 0.52), (0.65, 0.52), (0.95, 1.0))

    def __post_init__(self) -> None:
        if not isinstance(self.polygon, (tuple, list)) or len(self.polygon) < 3:
            raise LaneConfigurationError("ROI polygon requires at least three points")
        points = tuple(_pair(point, "ROI point") for point in self.polygon)
        if any(not 0.0 <= x <= 1.0 or not 0.0 <= y <= 1.0 for x, y in points):
            raise LaneConfigurationError("ROI coordinates must be normalized to 0..1")
        object.__setattr__(self, "polygon", points)

    def pixels(self, width: int, height: int) -> tuple[tuple[int, int], ...]:
        if type(width) is not int or type(height) is not int or width < 2 or height < 2:
            raise LaneConfigurationError("ROI dimensions must be positive integers")
        return tuple((round(x * (width - 1)), round(y * (height - 1))) for x, y in self.polygon)

    @classmethod
    def from_mapping(cls, mapping: dict[str, Any]) -> "ROIConfig":
        if set(mapping) != {"polygon"}:
            raise LaneConfigurationError("ROI mapping must contain only polygon")
        return cls(tuple(tuple(point) for point in mapping["polygon"]))


@dataclass(frozen=True)
class LaneConfig:
    """Classical-vision lane settings; pixel thresholds are image-operation parameters."""

    roi: ROIConfig = field(default_factory=ROIConfig)
    color_profiles: tuple[str, ...] = ("white", "yellow")
    white_hsv_lower: tuple[int, int, int] = (0, 0, 170)
    white_hsv_upper: tuple[int, int, int] = (180, 80, 255)
    yellow_hsv_lower: tuple[int, int, int] = (15, 50, 80)
    yellow_hsv_upper: tuple[int, int, int] = (45, 255, 255)
    hough_threshold: int = 20
    hough_min_line_length: float = 20.0
    hough_max_line_gap: float = 30.0
    min_line_slope: float = 0.25
    min_boundary_points: int = 2
    max_missing_frames: int = 3
    smoothing_alpha: float = 0.35
    obstacle_min_area: float = 80.0
    obstacle_max_area_fraction: float = 0.35

    def __post_init__(self) -> None:
        if not isinstance(self.roi, ROIConfig):
            raise LaneConfigurationError("roi must be ROIConfig")
        if not self.color_profiles or any(name not in {"white", "yellow"} for name in self.color_profiles):
            raise LaneConfigurationError("color_profiles must contain white/yellow")
        for name in ("white_hsv_lower", "white_hsv_upper", "yellow_hsv_lower", "yellow_hsv_upper"):
            values = getattr(self, name)
            if not isinstance(values, (tuple, list)) or len(values) != 3 or any(type(v) is not int for v in values):
                raise LaneConfigurationError(f"{name} must contain three integers")
            if any(v < 0 or v > 255 for v in values) or values[0] > 180:
                raise LaneConfigurationError(f"{name} contains an invalid HSV value")
        if self.hough_threshold < 1 or self.hough_min_line_length <= 0 or self.hough_max_line_gap < 0:
            raise LaneConfigurationError("invalid Hough parameters")
        if self.min_line_slope <= 0 or self.min_boundary_points < 2 or self.max_missing_frames < 0:
            raise LaneConfigurationError("invalid lane geometry/tracking parameters")
        if not 0 < self.smoothing_alpha <= 1:
            raise LaneConfigurationError("smoothing_alpha must be within (0, 1]")
        if self.obstacle_min_area <= 0 or not 0 < self.obstacle_max_area_fraction <= 1:
            raise LaneConfigurationError("invalid obstacle candidate area limits")

    @classmethod
    def from_mapping(cls, mapping: dict[str, Any]) -> "LaneConfig":
        allowed = set(cls.__dataclass_fields__)  # type: ignore[attr-defined]
        unknown = set(mapping) - allowed
        if unknown:
            raise LaneConfigurationError(f"unknown lane fields: {sorted(unknown)}")
        values = dict(mapping)
        if "roi" in values and not isinstance(values["roi"], ROIConfig):
            values["roi"] = ROIConfig.from_mapping(values["roi"])
        for key in ("color_profiles",):
            if key in values:
                values[key] = tuple(values[key])
        return cls(**values)
