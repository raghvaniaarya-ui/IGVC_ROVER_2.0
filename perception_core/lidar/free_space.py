"""Conservative observational free-space and proximity-zone calculations."""
from __future__ import annotations
from dataclasses import dataclass
from .models import LidarMeasurement
from .config import LidarConfig, SectorConfig, SafetyZoneConfig

@dataclass(frozen=True)
class FreeSpaceSector:
    name: str
    nearest_distance_mm: float | None
    valid_fraction: float
    blocked: bool
    insufficient_data: bool
    confidence: float

def estimate_free_space(measurements: list[LidarMeasurement], config: LidarConfig | None = None,
                        obstacle_distance_mm: float = 1000.0) -> list[FreeSpaceSector]:
    config = config or LidarConfig(); result=[]
    for sector in config.sectors:
        # expected 1-degree bins, allowing the wrap-around front sector
        covered = [m for m in measurements if sector.contains(m.angle_deg)]
        valid = [m for m in covered if m.valid]
        start, end = sector.start_deg % 360.0, sector.end_deg % 360.0
        width = (end - start) % 360.0 or 360.0
        # A sparse set of returns must not look fully observed merely because
        # every received point happened to be valid. A1 scans are approximately
        # one-degree samples, so compare against the sector's expected bins.
        expected_bins = max(1, round(width))
        fraction = min(1.0, len(valid) / expected_bins)
        nearest = min((m.distance_mm for m in valid), default=None)
        insufficient = fraction < config.min_sector_valid_fraction or not valid
        result.append(FreeSpaceSector(sector.name, nearest, fraction,
                                      bool(nearest is not None and nearest < obstacle_distance_mm),
                                      insufficient, 0.0 if insufficient else min(1.0, fraction)))
    return result

@dataclass(frozen=True)
class SafetyZoneStatus:
    name: str
    state: str
    nearest_distance_mm: float | None
    valid_measurements: int

def monitor_safety_zones(measurements: list[LidarMeasurement], zones: list[SafetyZoneConfig]) -> list[SafetyZoneStatus]:
    statuses=[]
    for zone in zones:
        valid=[m for m in measurements if m.valid and SectorConfig(zone.name,zone.start_deg,zone.end_deg).contains(m.angle_deg)]
        nearest=min((m.distance_mm for m in valid), default=None)
        state = "unknown" if nearest is None else "critical" if nearest <= zone.critical_mm else "warning" if nearest <= zone.warning_mm else "clear"
        statuses.append(SafetyZoneStatus(zone.name,state,nearest,len(valid)))
    return statuses
