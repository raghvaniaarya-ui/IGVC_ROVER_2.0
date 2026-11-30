"""Classical lane and road-feature detector built on Phase 02 preprocessing."""

from dataclasses import replace
import logging
import time

import cv2
import numpy as np

from ..contracts import ImageFrame, valid_image
from ..preprocessing import ImagePreprocessor, PreprocessingConfig
from .config import LaneConfig
from .models import (LaneBoundary, ObstacleCandidate, PerceptionResult,
                     RoadFeatureCandidate, TrackingStatus)
from .roi import ROIMask

LOGGER = logging.getLogger(__name__)


class LaneDetector:
    """Detect lane-marking candidates and conservative road features."""

    def __init__(self, config: LaneConfig | None = None,
                 preprocessor: ImagePreprocessor | None = None) -> None:
        self.config = config or LaneConfig()
        self.preprocessor = preprocessor or ImagePreprocessor(PreprocessingConfig(
            color_space="BGR", normalize=False, threshold_mode="none", canny_low=50, canny_high=150))
        self.roi = ROIMask(self.config.roi)

    def detect(self, frame: ImageFrame | np.ndarray) -> PerceptionResult:
        started = time.perf_counter_ns()
        if isinstance(frame, ImageFrame):
            metadata = frame.metadata()
        elif valid_image(frame):
            metadata = {"source_id": "array:synthetic", "frame_id": "camera_optical_frame",
                        "encoding": "bgr8", "evidence_class": "MOCK", "motor_output": "DISABLED"}
        else:
            return self._invalid_result(started, "input is not a valid ImageFrame or BGR image")
        try:
            processed = self.preprocessor.process(frame)
            image = processed.image
            if image.ndim != 3 or image.shape[2] != 3:
                return self._invalid_result(started, "lane detector requires a 3-channel BGR preprocessor output", metadata, image.shape[1::-1])
            roi_mask = self.roi.mask(image.shape[1], image.shape[0])
            lane_mask = self._lane_mask(image, roi_mask, processed.edges)
            left, right = self._fit_boundaries(lane_mask)
            center, width, curvature, confidence = self._geometry(left, right, image.shape[1], image.shape[0])
            obstacles = self._obstacle_candidates(processed.gray, roi_mask, lane_mask)
            features = self._features(roi_mask, left, right)
            result = PerceptionResult(
                frame_id=metadata.get("frame_id", "camera_optical_frame"), source_id=metadata.get("source_id", "unknown"),
                sequence=metadata.get("sequence"), acquisition_timestamp_ns=metadata.get("acquisition_timestamp_ns"),
                timestamp_domain=metadata.get("timestamp_domain"), image_size=(image.shape[1], image.shape[0]),
                left_boundary=left, right_boundary=right, lane_center_x=center, lane_width_pixels=width,
                curvature_pixels=curvature, confidence=confidence, tracking_status=TrackingStatus.DETECTED,
                road_features=features, obstacle_candidates=obstacles,
                processing_duration_ms=(time.perf_counter_ns() - started) / 1e6,
                valid=True, roi_mask=roi_mask, lane_mask=lane_mask)
            LOGGER.debug("lane detection source=%s sequence=%s confidence=%.3f duration_ms=%.3f",
                         result.source_id, result.sequence, result.confidence, result.processing_duration_ms)
            return result
        except (ValueError, cv2.error, FloatingPointError) as error:
            LOGGER.warning("lane detection rejected frame: %s", error)
            return self._invalid_result(started, f"processing error: {error}", metadata, frame.image.shape[1::-1] if isinstance(frame, ImageFrame) else frame.shape[1::-1])

    def _lane_mask(self, image: np.ndarray, roi_mask: np.ndarray, edges: np.ndarray) -> np.ndarray:
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        mask = np.zeros(roi_mask.shape, dtype=np.uint8)
        profiles = {"white": (self.config.white_hsv_lower, self.config.white_hsv_upper),
                    "yellow": (self.config.yellow_hsv_lower, self.config.yellow_hsv_upper)}
        for name in self.config.color_profiles:
            lower, upper = profiles[name]
            mask = cv2.bitwise_or(mask, cv2.inRange(hsv, np.asarray(lower), np.asarray(upper)))
        mask = cv2.bitwise_and(mask, roi_mask)
        edge_mask = cv2.bitwise_and(edges, roi_mask)
        return cv2.bitwise_or(mask, edge_mask)

    def _fit_boundaries(self, mask: np.ndarray) -> tuple[LaneBoundary | None, LaneBoundary | None]:
        lines = cv2.HoughLinesP(mask, 1, np.pi / 180, self.config.hough_threshold,
                                minLineLength=self.config.hough_min_line_length,
                                maxLineGap=self.config.hough_max_line_gap)
        if lines is None:
            return None, None
        height, width = mask.shape
        candidates = {"left": [], "right": []}
        for raw in lines.reshape(-1, 4):
            x1, y1, x2, y2 = map(float, raw)
            dy = y2 - y1
            dx = x2 - x1
            if abs(dy) < 1 or abs(dx / dy) < self.config.min_line_slope:
                continue
            midpoint_x = (x1 + x2) / 2
            side = "left" if midpoint_x < width / 2 else "right"
            candidates[side].extend([(x1, y1), (x2, y2)])
        result = []
        for side in ("left", "right"):
            points = candidates[side]
            if len(points) < self.config.min_boundary_points:
                result.append(None)
                continue
            ys = np.asarray([point[1] for point in points], dtype=np.float64)
            xs = np.asarray([point[0] for point in points], dtype=np.float64)
            degree = min(2, len(points) - 1)
            coefficients = np.polyfit(ys, xs, degree)
            if degree < 2:
                coefficients = np.pad(coefficients, (2 - degree, 0))
            if not np.isfinite(coefficients).all():
                result.append(None)
                continue
            confidence = min(1.0, 0.35 + 0.08 * len(points))
            result.append(LaneBoundary(side, tuple(float(v) for v in coefficients), tuple(points), confidence))
        return result[0], result[1]

    def _geometry(self, left: LaneBoundary | None, right: LaneBoundary | None,
                  width: int, height: int) -> tuple[float | None, float | None, float | None, float]:
        if left is None and right is None:
            return None, None, None, 0.0
        y = float(height - 1)
        top = float(round(height * 0.55))
        lane_width = None
        center = None
        if left is not None and right is not None:
            left_bottom, right_bottom = left.x_at(y), right.x_at(y)
            left_top, right_top = left.x_at(top), right.x_at(top)
            if not left_bottom < right_bottom or not left_top < right_top:
                return None, None, None, 0.0
            lane_width = right_bottom - left_bottom
            center = (left_bottom + right_bottom) / 2
            if lane_width <= width * 0.05 or lane_width > width * 1.2:
                return None, None, None, 0.0
            left_curvature = self._curvature(left, y)
            right_curvature = self._curvature(right, y)
            curvature = (left_curvature + right_curvature) if left_curvature is not None and right_curvature is not None else None
            confidence = min(left.confidence, right.confidence, 1.0)
            return center, lane_width, curvature / 2 if curvature is not None else None, confidence
        boundary = left or right
        assert boundary is not None
        confidence = boundary.confidence * 0.55
        return None, None, self._curvature(boundary, y), confidence

    @staticmethod
    def _curvature(boundary: LaneBoundary, y: float) -> float | None:
        a, b, _ = boundary.polynomial_x_by_y
        if abs(a) < 1e-9:
            return None
        denominator = abs(2 * a)
        return float(((1 + (2 * a * y + b) ** 2) ** 1.5) / denominator)

    def _obstacle_candidates(self, gray: np.ndarray, roi_mask: np.ndarray, lane_mask: np.ndarray) -> tuple[ObstacleCandidate, ...]:
        _, bright = cv2.threshold(gray, 180, 255, cv2.THRESH_BINARY)
        candidate_mask = cv2.bitwise_and(bright, roi_mask)
        contours, _ = cv2.findContours(candidate_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        max_area = gray.shape[0] * gray.shape[1] * self.config.obstacle_max_area_fraction
        output = []
        for contour in contours:
            area = float(cv2.contourArea(contour))
            if not self.config.obstacle_min_area <= area <= max_area:
                continue
            x, y, w, h = cv2.boundingRect(contour)
            aspect = max(w / max(h, 1), h / max(w, 1))
            extent = area / max(float(w * h), 1.0)
            if aspect > 6.0 or extent < 0.15:
                continue
            confidence = min(1.0, area / max(self.config.obstacle_min_area * 5, 1))
            output.append(ObstacleCandidate((x, y, w, h), area, confidence))
        return tuple(output)

    @staticmethod
    def _features(mask: np.ndarray, left: LaneBoundary | None, right: LaneBoundary | None) -> tuple[RoadFeatureCandidate, ...]:
        nonzero = cv2.findNonZero(mask)
        polygon = () if nonzero is None else tuple(
            (int(x), int(y)) for x, y in nonzero.reshape(-1, 2)[::max(1, len(nonzero) // 20)])
        features = [RoadFeatureCandidate("road_roi", polygon, 1.0)]
        if left is not None:
            features.append(RoadFeatureCandidate("left_boundary", tuple((int(x), int(y)) for x, y in left.points), left.confidence))
        if right is not None:
            features.append(RoadFeatureCandidate("right_boundary", tuple((int(x), int(y)) for x, y in right.points), right.confidence))
        return tuple(features)

    @staticmethod
    def _invalid_result(started: int, reason: str, metadata: dict | None = None,
                        image_size: tuple[int, int] = (1, 1)) -> PerceptionResult:
        metadata = metadata or {}
        return PerceptionResult(metadata.get("frame_id", "camera_optical_frame"), metadata.get("source_id", "unknown"),
                                metadata.get("sequence"), metadata.get("acquisition_timestamp_ns"),
                                metadata.get("timestamp_domain"), image_size, None, None, None, None, None, 0.0,
                                TrackingStatus.INVALID, processing_duration_ms=(time.perf_counter_ns() - started) / 1e6,
                                valid=False, reason=reason)
