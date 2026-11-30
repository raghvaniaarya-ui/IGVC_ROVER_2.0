"""Classical, conservative obstacle-candidate clustering."""
from __future__ import annotations
from dataclasses import dataclass
import math
from .models import LidarMeasurement, normalize_angle
from .config import LidarConfig, SectorConfig

@dataclass(frozen=True)
class ObstacleCandidate:
    candidate_id: int
    angle_deg: float
    distance_mm: float
    angular_start_deg: float
    angular_end_deg: float
    width_mm: float | None
    confidence: float
    sector: str
    point_count: int

def _angle_gap(a: float, b: float) -> float:
    return abs((b-a+180) % 360 - 180)

def detect_obstacles(measurements: list[LidarMeasurement], config: LidarConfig | None = None) -> list[ObstacleCandidate]:
    config = config or LidarConfig()
    points = sorted([m.normalized() for m in measurements if m.valid], key=lambda m: m.angle_deg)
    if not points: return []
    clusters: list[list[LidarMeasurement]] = [[points[0]]]
    for m in points[1:]:
        previous = clusters[-1][-1]
        gap = _angle_gap(previous.angle_deg, m.angle_deg)
        if gap <= 8.0 and abs(previous.distance_mm-m.distance_mm) <= config.cluster_gap_mm:
            clusters[-1].append(m)
        else: clusters.append([m])
    if len(clusters) > 1 and _angle_gap(clusters[-1][-1].angle_deg, clusters[0][0].angle_deg) <= 8.0:
        clusters[0] = clusters[-1] + clusters[0]; clusters.pop()
    result=[]
    for idx, cluster in enumerate(clusters):
        if len(cluster) < config.min_cluster_points: continue
        nearest = min(cluster, key=lambda m:m.distance_mm)
        angle = sum(m.angle_deg for m in cluster)/len(cluster)
        span = _angle_gap(cluster[0].angle_deg, cluster[-1].angle_deg)
        width = 2 * nearest.distance_mm * math.sin(math.radians(span)/2) if span else None
        sector = next((s.name for s in config.sectors if s.contains(angle)), "unknown")
        confidence = min(1.0, 0.35 + 0.1*len(cluster) + 0.2*max(0, 1-nearest.distance_mm/config.max_range_mm))
        result.append(ObstacleCandidate(idx, angle, nearest.distance_mm, cluster[0].angle_deg,
                                        cluster[-1].angle_deg, width, confidence, sector, len(cluster)))
    return result
