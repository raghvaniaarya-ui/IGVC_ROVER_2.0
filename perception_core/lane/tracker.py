"""Timestamp-aware temporal lane tracking with bounded stale persistence."""

from dataclasses import replace

from .config import LaneConfig
from .models import LaneBoundary, PerceptionResult, TrackingStatus


class LaneTracker:
    """Smooth valid detections and reset after bounded missing/discontinuous frames."""

    def __init__(self, config: LaneConfig | None = None) -> None:
        self.config = config or LaneConfig()
        self._last: PerceptionResult | None = None
        self._missing = 0

    @property
    def missing_frames(self) -> int:
        return self._missing

    def reset(self) -> None:
        self._last = None
        self._missing = 0

    def update(self, result: PerceptionResult) -> PerceptionResult:
        if not result.valid or not result.has_lane or result.confidence <= 0:
            self._missing += 1
            return self._predict_or_reset(result)
        if self._last is None or not self._same_source(result, self._last):
            self._last = result
            self._missing = 0
            return result.with_tracking(TrackingStatus.DETECTED)
        if (result.acquisition_timestamp_ns is not None and self._last.acquisition_timestamp_ns is not None
                and result.acquisition_timestamp_ns < self._last.acquisition_timestamp_ns):
            self.reset()
            return result.with_tracking(TrackingStatus.INVALID, valid=False, reason="timestamp moved backwards")
        alpha = self.config.smoothing_alpha
        left = self._smooth(self._last.left_boundary, result.left_boundary, alpha)
        right = self._smooth(self._last.right_boundary, result.right_boundary, alpha)
        self._missing = 0
        self._last = replace(result, left_boundary=left, right_boundary=right,
                             confidence=min(result.confidence, max((left.confidence if left else 0),
                                                                     (right.confidence if right else 0))))
        return self._last.with_tracking(TrackingStatus.SMOOTHED)

    def _predict_or_reset(self, result: PerceptionResult) -> PerceptionResult:
        if self._last is None or self._missing > self.config.max_missing_frames:
            if self._missing > self.config.max_missing_frames:
                self.reset()
            return result.with_tracking(TrackingStatus.LOST, valid=False, confidence=0.0,
                                        reason=result.reason or "lane track unavailable")
        decay = max(0.0, 1.0 - self._missing / (self.config.max_missing_frames + 1))
        predicted = replace(result, left_boundary=self._last.left_boundary, right_boundary=self._last.right_boundary,
                            lane_center_x=self._last.lane_center_x, lane_width_pixels=self._last.lane_width_pixels,
                            curvature_pixels=self._last.curvature_pixels, confidence=self._last.confidence * decay,
                            road_features=self._last.road_features, tracking_status=TrackingStatus.PREDICTED,
                            valid=True, reason="temporary lane detection loss")
        return predicted

    @staticmethod
    def _same_source(current: PerceptionResult, previous: PerceptionResult) -> bool:
        return current.source_id == previous.source_id and current.frame_id == previous.frame_id

    @staticmethod
    def _smooth(previous: LaneBoundary | None, current: LaneBoundary | None, alpha: float) -> LaneBoundary | None:
        if previous is None:
            return current
        if current is None:
            return previous
        coefficients = tuple(alpha * now + (1 - alpha) * old
                             for old, now in zip(previous.polynomial_x_by_y, current.polynomial_x_by_y))
        points = current.points
        return LaneBoundary(current.side, coefficients, points, min(1.0, alpha * current.confidence + (1 - alpha) * previous.confidence))
