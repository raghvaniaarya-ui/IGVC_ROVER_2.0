"""Structured camera/lane output contracts."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Any
from ..lane.models import PerceptionResult

class CameraStatus(str, Enum): CONNECTED="CONNECTED"; INVALID="INVALID"; RECONNECTING="RECONNECTING"; DISCONNECTED="DISCONNECTED"; EOF="EOF"

@dataclass(frozen=True)
class CameraHealth:
    status: CameraStatus
    reason: str = ""
    source: str = ""
    backend: str = ""
    reconnect_attempts: int = 0

@dataclass(frozen=True)
class CameraPerceptionOutput:
    timestamp_ns: int | None
    frame_id: str | None
    sequence: int | None
    resolution: tuple[int, int] | None
    camera_valid: bool
    health: CameraHealth
    lane: PerceptionResult | None
    acquisition_ms: float
    processing_ms: float
    total_ms: float
    stale: bool = False
    reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        lane = self.lane
        return {"timestamp_ns": self.timestamp_ns, "frame_id": self.frame_id, "sequence": self.sequence,
                "resolution": self.resolution, "camera_valid": self.camera_valid,
                "health": self.health.status.value, "health_reason": self.health.reason,
                "lane_center_x": lane.lane_center_x if lane else None,
                "lane_width_pixels": lane.lane_width_pixels if lane else None,
                "confidence": lane.confidence if lane else 0.0,
                "acquisition_ms": self.acquisition_ms, "processing_ms": self.processing_ms,
                "total_ms": self.total_ms, "stale": self.stale, "reason": self.reason,
                "motor_output": "DISABLED"}
