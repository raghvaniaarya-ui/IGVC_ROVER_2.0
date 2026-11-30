"""Optional conservative median/outlier filtering."""
from __future__ import annotations
from statistics import median
from .models import LidarMeasurement

def median_filter(measurements: list[LidarMeasurement], window: int = 3) -> list[LidarMeasurement]:
    if window < 1 or window % 2 == 0: raise ValueError("window must be positive and odd")
    half = window // 2; result = []
    for i, m in enumerate(measurements):
        values = [x.distance_mm for x in measurements[max(0,i-half):i+half+1] if x.valid]
        result.append(LidarMeasurement(m.angle_deg, median(values) if values else m.distance_mm,
                                       m.quality, m.valid, m.timestamp))
    return result

def reject_outliers(measurements: list[LidarMeasurement], max_jump_mm: float = 500.0) -> list[LidarMeasurement]:
    if max_jump_mm < 0: raise ValueError("max_jump_mm must be non-negative")
    if not measurements: return []
    result = [measurements[0]]
    for previous, current in zip(measurements, measurements[1:]):
        valid = current.valid and abs(current.distance_mm - previous.distance_mm) <= max_jump_mm
        result.append(LidarMeasurement(current.angle_deg, current.distance_mm, current.quality,
                                       valid, current.timestamp))
    return result
