"""RPLIDAR A1 acquisition adapter using the supported ``rplidar`` SDK.

The SDK is imported lazily so synthetic/replay operation never needs hardware or a
serial package.  No movement or actuator interfaces exist in this module.
"""
from __future__ import annotations
import logging
import threading
import time
from typing import Any, Iterator
from .config import LidarConfig
from .models import LidarMeasurement, LidarScan

LOG = logging.getLogger(__name__)

class LidarConnectionError(RuntimeError): pass

class RplidarAcquisition:
    def __init__(self, config: LidarConfig | None = None, lidar_factory: Any = None):
        self.config = config or LidarConfig(); self._factory = lidar_factory
        self._lidar = None; self._lock = threading.Lock(); self._running = False; self._scan_id = 0

    @property
    def connected(self) -> bool: return self._lidar is not None

    def connect(self) -> None:
        with self._lock:
            if self._lidar is not None: raise LidarConnectionError("LiDAR is already connected")
            factory = self._factory
            if factory is None:
                try:
                    from rplidar import RPLidar
                except ImportError as exc:
                    raise LidarConnectionError("Install optional dependency 'rplidar' in the isolated environment") from exc
                # A1M8 needs a short motor spin-up interval after DTR is released.
                # The upstream SDK starts the motor again inside iter_scans() but
                # does not wait, which can make the first response descriptor/body
                # incomplete ("Wrong body size"). The SDK's parser remains intact.
                delay = self.config.motor_start_delay_s
                class A1RPLidar(RPLidar):
                    def start_motor(self):
                        super().start_motor()
                        if delay:
                            time.sleep(delay)
                factory = A1RPLidar
            try:
                self._lidar = factory(self.config.port, baudrate=self.config.baudrate,
                                      timeout=self.config.serial_timeout_s)
                info = self._lidar.get_info() if hasattr(self._lidar, "get_info") else None
                health = self._lidar.get_health() if hasattr(self._lidar, "get_health") else None
                LOG.info("Connected to %s (%s), health=%s", self.config.port, info, health)
            except Exception as exc:
                self._lidar = None
                raise LidarConnectionError(f"Unable to connect to {self.config.port}: {exc}") from exc

    def scans(self) -> Iterator[LidarScan]:
        if self._lidar is None: raise LidarConnectionError("connect() must be called first")
        self._running = True
        try:
            iterator = self._lidar.iter_scans()
            for raw_scan in iterator:
                if not self._running: break
                measurements = [LidarMeasurement(float(angle), float(distance), int(quality), distance > 0)
                                for quality, angle, distance in raw_scan]
                self._scan_id += 1
                yield LidarScan.now(self._scan_id, measurements, source_id=self.config.port,
                                    sensor_model=self.config.sensor_model)
        except Exception as exc:
            if self._running: raise LidarConnectionError(f"Scan acquisition failed: {exc}") from exc
        finally:
            self.stop()

    def stop(self) -> None:
        self._running = False
        with self._lock:
            if self._lidar is not None:
                try:
                    if hasattr(self._lidar, "stop"): self._lidar.stop()
                    if hasattr(self._lidar, "disconnect"): self._lidar.disconnect()
                finally: self._lidar = None

    def __enter__(self): self.connect(); return self
    def __exit__(self, *_): self.stop()
