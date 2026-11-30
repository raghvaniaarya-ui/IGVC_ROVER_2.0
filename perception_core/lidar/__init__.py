"""ROS-independent RPLIDAR perception primitives.

All outputs are observational.  This package never issues motor or actuator commands.
"""

from .models import LidarMeasurement, LidarScan, CartesianPoint, normalize_angle
from .config import LidarConfig, SectorConfig, SafetyZoneConfig
from .processing import validate_measurement, filter_scan, scan_to_points
from .obstacle_detection import ObstacleCandidate, detect_obstacles
from .free_space import FreeSpaceSector, estimate_free_space

__all__ = [
    "LidarMeasurement", "LidarScan", "CartesianPoint", "normalize_angle",
    "LidarConfig", "SectorConfig", "SafetyZoneConfig", "validate_measurement",
    "filter_scan", "scan_to_points", "ObstacleCandidate", "detect_obstacles",
    "FreeSpaceSector", "estimate_free_space",
]
