"""Validation, filtering and polar-to-Cartesian conversion."""
from __future__ import annotations
from collections import defaultdict
from .models import LidarMeasurement, LidarScan, CartesianPoint, normalize_angle
from .config import LidarConfig, SectorConfig

def validate_measurement(m: LidarMeasurement, config: LidarConfig) -> bool:
    return (m.valid and 0 <= float(m.quality) and float(m.quality) >= config.min_quality
            and config.min_range_mm <= m.distance_mm <= config.max_range_mm)

def filter_scan(scan: LidarScan, config: LidarConfig) -> LidarScan:
    """Return a filtered copy while retaining the original in raw_measurements."""
    raw = list(scan.measurements)
    valid = [m.normalized() for m in raw if validate_measurement(m, config)]
    return LidarScan(scan.scan_id, scan.timestamp, scan.source_id, scan.sensor_model,
                     valid, scan.complete, raw)

def scan_to_points(scan: LidarScan) -> list[CartesianPoint]:
    return [m.to_cartesian() for m in scan.valid_measurements()]

def sector_measurements(measurements: list[LidarMeasurement], sector: SectorConfig) -> list[LidarMeasurement]:
    return [m for m in measurements if sector.contains(m.angle_deg)]

def normalize_scan(measurements: list[LidarMeasurement], resolution_deg: float = 1.0) -> list[LidarMeasurement]:
    """Deduplicate into angular bins, keeping the nearest valid return."""
    if resolution_deg <= 0: raise ValueError("resolution_deg must be positive")
    bins: dict[int, LidarMeasurement] = {}
    for m in measurements:
        key = int(normalize_angle(m.angle_deg) / resolution_deg)
        if key not in bins or m.distance_mm < bins[key].distance_mm: bins[key] = m.normalized()
    return sorted(bins.values(), key=lambda x: x.angle_deg)
