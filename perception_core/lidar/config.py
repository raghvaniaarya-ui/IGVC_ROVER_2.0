"""Validated LiDAR settings.  Configuration is observational and actuator-free."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any

class LidarConfigurationError(ValueError): pass

@dataclass(frozen=True)
class SectorConfig:
    name: str
    start_deg: float
    end_deg: float
    def contains(self, angle: float) -> bool:
        angle %= 360
        start, end = self.start_deg % 360, self.end_deg % 360
        return start <= angle <= end if start <= end else angle >= start or angle <= end

@dataclass(frozen=True)
class SafetyZoneConfig:
    name: str
    start_deg: float
    end_deg: float
    warning_mm: float
    critical_mm: float
    def __post_init__(self):
        if self.warning_mm <= self.critical_mm or self.critical_mm <= 0:
            raise LidarConfigurationError("warning_mm must exceed positive critical_mm")

@dataclass(frozen=True)
class LidarConfig:
    port: str = "COM5"
    baudrate: int = 115200
    serial_timeout_s: float = 2.0
    sensor_model: str = "RPLIDAR A1M8"
    min_range_mm: float = 150.0
    max_range_mm: float = 12000.0
    min_quality: float = 0.0
    outlier_gap_mm: float = 500.0
    cluster_gap_mm: float = 250.0
    min_cluster_points: int = 2
    min_sector_valid_fraction: float = 0.25
    display_max_range_mm: float = 6000.0
    display_hz: float = 10.0
    motor_start_delay_s: float = 0.5
    sectors: tuple[SectorConfig, ...] = field(default_factory=lambda: (
        SectorConfig("front", 337.5, 22.5), SectorConfig("front_left", 22.5, 67.5),
        SectorConfig("left", 67.5, 112.5), SectorConfig("rear", 112.5, 247.5),
        SectorConfig("right", 247.5, 292.5), SectorConfig("front_right", 292.5, 337.5)))

    def __post_init__(self):
        if not self.port or self.baudrate <= 0 or self.serial_timeout_s <= 0 or self.min_range_mm <= 0 or self.max_range_mm <= self.min_range_mm:
            raise LidarConfigurationError("invalid port, baudrate or range")
        if self.min_cluster_points < 1 or self.cluster_gap_mm <= 0 or self.outlier_gap_mm < 0:
            raise LidarConfigurationError("invalid filtering/clustering settings")
        if not 0 <= self.min_sector_valid_fraction <= 1 or self.display_hz <= 0 or self.motor_start_delay_s < 0:
            raise LidarConfigurationError("invalid confidence/display settings")

    @classmethod
    def from_mapping(cls, data: dict[str, Any]) -> "LidarConfig":
        allowed = set(cls.__dataclass_fields__) - {"sectors"}
        unknown = set(data) - allowed - {"sectors"}
        if unknown: raise LidarConfigurationError(f"unknown LiDAR settings: {sorted(unknown)}")
        sectors = tuple(SectorConfig(**s) for s in data.get("sectors", [])) or cls().sectors
        return cls(**{k: v for k, v in data.items() if k != "sectors"}, sectors=sectors)
