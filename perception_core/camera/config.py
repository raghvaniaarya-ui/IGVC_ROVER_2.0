"""Validated real-camera settings."""
from __future__ import annotations
from dataclasses import dataclass

class CameraConfigurationError(ValueError): pass

@dataclass(frozen=True)
class CameraConfig:
    source: int | str = 0
    backend: str = "dshow"
    width: int = 1280
    height: int = 720
    fps: float = 30.0
    reconnect_attempts: int = 3
    reconnect_delay_s: float = 0.5
    invalid_frame_limit: int = 3
    open_timeout_s: float = 5.0
    read_timeout_s: float = 2.0
    stale_after_s: float = 1.0
    min_frame_std: float = 1.0

    @property
    def camera_source(self):
        """Compatibility name used by the approved acquisition source."""
        return self.source

    @property
    def mock_frames(self):
        return 180

    def __post_init__(self):
        if not ((type(self.source) is int and 0 <= self.source <= 255) or isinstance(self.source, str)):
            raise CameraConfigurationError("source must be a camera index or path")
        if self.backend not in {"auto", "dshow", "msmf", "v4l2"}: raise CameraConfigurationError("unsupported backend")
        if type(self.width) is not int or type(self.height) is not int or self.width < 2 or self.height < 2:
            raise CameraConfigurationError("width/height must be positive integers")
        if self.fps <= 0 or self.reconnect_attempts < 0 or self.reconnect_delay_s < 0 or self.invalid_frame_limit < 1:
            raise CameraConfigurationError("invalid acquisition settings")
        if self.open_timeout_s <= 0 or self.read_timeout_s <= 0 or self.stale_after_s <= 0 or self.min_frame_std < 0:
            raise CameraConfigurationError("timeouts must be positive")
