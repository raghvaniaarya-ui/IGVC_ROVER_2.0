"""Typed LiDAR data model; distances are millimetres and angles are degrees."""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timezone
import math

def normalize_angle(angle_deg: float) -> float:
    """Return an angle in [0, 360), preserving the forward=0 convention."""
    if not math.isfinite(angle_deg):
        raise ValueError("angle must be finite")
    return angle_deg % 360.0

@dataclass(frozen=True)
class CartesianPoint:
    x_mm: float
    y_mm: float
    angle_deg: float
    distance_mm: float

@dataclass(frozen=True)
class LidarMeasurement:
    angle_deg: float
    distance_mm: float
    quality: int | float = 0
    valid: bool = True
    timestamp: float | None = None

    def normalized(self) -> "LidarMeasurement":
        return LidarMeasurement(normalize_angle(self.angle_deg), self.distance_mm,
                                self.quality, self.valid, self.timestamp)

    def to_cartesian(self) -> CartesianPoint:
        theta = math.radians(normalize_angle(self.angle_deg))
        return CartesianPoint(self.distance_mm * math.cos(theta),
                              self.distance_mm * math.sin(theta),
                              normalize_angle(self.angle_deg), self.distance_mm)

@dataclass
class LidarScan:
    scan_id: int
    timestamp: float
    source_id: str = "rplidar-a1m8"
    sensor_model: str = "RPLIDAR A1M8"
    measurements: list[LidarMeasurement] = field(default_factory=list)
    complete: bool = True
    raw_measurements: list[LidarMeasurement] | None = None

    @classmethod
    def now(cls, scan_id: int, measurements: list[LidarMeasurement], **kwargs) -> "LidarScan":
        return cls(scan_id, datetime.now(timezone.utc).timestamp(), measurements=measurements, **kwargs)

    def valid_measurements(self) -> list[LidarMeasurement]:
        return [m for m in self.measurements if m.valid]

    def to_dict(self) -> dict:
        return {"scan_id": self.scan_id, "timestamp": self.timestamp, "source_id": self.source_id,
                "sensor_model": self.sensor_model, "complete": self.complete,
                "measurements": [{"angle_deg": m.angle_deg, "distance_mm": m.distance_mm,
                                   "quality": m.quality, "valid": m.valid, "timestamp": m.timestamp}
                                  for m in self.measurements]}
