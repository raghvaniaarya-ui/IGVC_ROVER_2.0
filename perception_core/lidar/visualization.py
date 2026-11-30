"""Optional non-blocking matplotlib 2D scan viewer."""
from __future__ import annotations
import math
from typing import Callable
from .models import LidarScan
from .obstacle_detection import ObstacleCandidate

class LidarVisualizer:
    def __init__(self, max_range_mm: float = 6000.0, update_hz: float = 10.0):
        self.max_range_mm=max_range_mm; self.update_hz=update_hz; self._plt=None; self._scatter=None; self._status=None

    def start(self, title: str = "AegisDrive LiDAR (2D)") -> None:
        try:
            import matplotlib.pyplot as plt
        except ImportError as exc: raise RuntimeError("Install optional lidar visualization dependencies") from exc
        self._plt=plt; self._plt.ion(); self._fig, self._ax=plt.subplots(subplot_kw={"aspect":"equal"}); self._ax.set_title(title)
        self._ax.set_xlim(-self.max_range_mm,self.max_range_mm); self._ax.set_ylim(-self.max_range_mm,self.max_range_mm)
        self._ax.axhline(0,color="gray",lw=.5); self._ax.axvline(0,color="gray",lw=.5); self._fig.show()

    def update(self, scan: LidarScan, obstacles: list[ObstacleCandidate] | None = None, status: str = "connected") -> None:
        if self._plt is None: raise RuntimeError("start() must be called first")
        points=[m.to_cartesian() for m in scan.valid_measurements() if m.distance_mm <= self.max_range_mm]
        if self._scatter is not None: self._scatter.remove()
        self._scatter=self._ax.scatter([p.x_mm for p in points],[p.y_mm for p in points],s=4)
        self._ax.set_xlabel(f"scan {scan.scan_id} | {status} | valid={len(points)}")
        self._plt.pause(1.0/self.update_hz)

    def stop(self) -> None:
        if self._plt is not None: self._plt.close("all"); self._plt=None
