"""Camera acquisition + existing Phase 03 lane detector integration."""
from __future__ import annotations
import time
import cv2
from dataclasses import dataclass
from ..acquisition.sources import CameraSource
from ..contracts import Status
from ..lane.detector import LaneDetector
from ..lane.config import LaneConfig
from .config import CameraConfig
from .models import CameraHealth, CameraPerceptionOutput, CameraStatus

@dataclass(frozen=True)
class _Reconnect:
    attempts: int; delay_s: float; invalid_frame_limit: int; open_timeout_s: float; read_timeout_s: float

class CameraPerceptionPipeline:
    """Reusable pipeline. It never emits control or actuator commands."""
    def __init__(self, config: CameraConfig | None = None, lane_config: LaneConfig | None = None,
                 source_factory=CameraSource, lane_detector_factory=LaneDetector):
        self.config=config or CameraConfig(); self._source_factory=source_factory; self._lane=lane_detector_factory(lane_config)
        self._source=None; self._last_timestamp=None; self.last_frame=None
        self._reconnect=_Reconnect(self.config.reconnect_attempts,self.config.reconnect_delay_s,self.config.invalid_frame_limit,self.config.open_timeout_s,self.config.read_timeout_s)

    def _ensure_source(self):
        if self._source is None:
            self._source=self._source_factory(self.config,self._reconnect)

    def read(self) -> CameraPerceptionOutput:
        started=time.perf_counter_ns(); self._ensure_source(); result=self._source.read(); acq_ms=(time.perf_counter_ns()-started)/1e6

        if result.status is not Status.CONNECTED or result.frame is None:
            status={Status.RECONNECTING:CameraStatus.RECONNECTING,Status.EXHAUSTED:CameraStatus.DISCONNECTED,
                    Status.EOF:CameraStatus.EOF,Status.CLOSED:CameraStatus.DISCONNECTED}.get(result.status,CameraStatus.INVALID)
            return CameraPerceptionOutput(None,None,None,None,False,CameraHealth(status,result.reason,str(self.config.source),self.config.backend,self._source.attempts),None,acq_ms,0.0,acq_ms,reason=result.reason)
        frame=result.frame; self.last_frame=frame; acq_ms=max(acq_ms, frame.read_duration_ms); stale=self._last_timestamp is not None and frame.receipt_monotonic_ns <= self._last_timestamp
        self._last_timestamp=frame.receipt_monotonic_ns
        age_s = max(0.0, (time.monotonic_ns() - frame.receipt_monotonic_ns) / 1e9)
        if stale or acq_ms / 1000.0 > self.config.stale_after_s or age_s > self.config.stale_after_s:
            reason = "stale frame" if stale or age_s > self.config.stale_after_s else "acquisition exceeded stale limit"
            return CameraPerceptionOutput(frame.acquisition_timestamp_ns,frame.frame_id,frame.sequence,frame.image.shape[1::-1],False,
                CameraHealth(CameraStatus.INVALID,reason,frame.source_id,frame.backend,self._source.attempts),None,acq_ms,0.0,acq_ms,True,reason)
        if float(cv2.cvtColor(frame.image, cv2.COLOR_BGR2GRAY).std()) < self.config.min_frame_std:
            reason="low-information frame"
            return CameraPerceptionOutput(frame.acquisition_timestamp_ns,frame.frame_id,frame.sequence,frame.image.shape[1::-1],False,
                CameraHealth(CameraStatus.INVALID,reason,frame.source_id,frame.backend,self._source.attempts),None,acq_ms,0.0,acq_ms,False,reason)
        process_start=time.perf_counter_ns(); lane=self._lane.detect(frame); process_ms=(time.perf_counter_ns()-process_start)/1e6
        return CameraPerceptionOutput(frame.acquisition_timestamp_ns,frame.frame_id,frame.sequence,frame.image.shape[1::-1],lane.valid,
            CameraHealth(CameraStatus.CONNECTED,"",frame.source_id,frame.backend,self._source.attempts),lane,acq_ms,process_ms,acq_ms+process_ms)

    def close(self):
        if self._source is not None: self._source.close(); self._source=None
    def __enter__(self): return self
    def __exit__(self,*_): self.close()
