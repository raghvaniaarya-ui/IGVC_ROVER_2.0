from dataclasses import replace

import cv2
import numpy as np
import pytest

from perception_core.contracts import ImageFrame
from perception_core.lane import (LaneConfig, LaneDetector, LaneTracker,
                                  LaneConfigurationError, ROIConfig, ROIMask,
                                  TrackingStatus, render_debug)
from perception_core.preprocessing import ImagePreprocessor, PreprocessingConfig


def road(width=640, height=480, *, left=True, right=True, curved=False, color=(255, 255, 255), dashed=False):
    image = np.zeros((height, width, 3), np.uint8)
    image[:] = (40, 40, 40)
    ys = np.linspace(height - 1, int(height * 0.52), 180).astype(int)
    for side in ("left", "right"):
        if (side == "left" and not left) or (side == "right" and not right):
            continue
        points = []
        for y in ys:
            offset = 0.0008 * (y - height * 0.8) ** 2 if curved else 0
            x = width / 2 + (-1 if side == "left" else 1) * (150 + offset * (-1 if side == "left" else 1))
            points.append((int(x + (height - y) * (-0.32 if side == "left" else 0.32)), int(y)))
        for index in range(0, len(points) - 1, 2 if dashed else 1):
            if not dashed or index % 4 < 2:
                cv2.line(image, points[index], points[index + 1], color, 7)
    return image


def frame(image, sequence=1, timestamp=1_000_000):
    return ImageFrame(image, sequence, "mock:lane", "MOCK", timestamp, "SYNTHETIC", timestamp + 10, 0.1)


def test_roi_mask_is_resolution_independent_and_polygon_shaped():
    config = ROIConfig(((0.1, 1.0), (0.4, 0.5), (0.6, 0.5), (0.9, 1.0)))
    mask = ROIMask(config).mask(320, 240)
    assert mask.shape == (240, 320) and mask.dtype == np.uint8
    assert mask[239, 32] == 255 and mask[0, 0] == 0


def test_roi_rejects_invalid_points_and_dimensions():
    with pytest.raises(LaneConfigurationError):
        ROIConfig(((0, 0), (1.2, 0), (1, 1)))
    with pytest.raises(LaneConfigurationError):
        ROIMask(ROIConfig()).mask(1, 10)


def test_detector_extracts_left_right_center_and_width():
    result = LaneDetector().detect(frame(road()))
    assert result.valid and result.left_boundary and result.right_boundary
    assert result.lane_center_x is not None and abs(result.lane_center_x - 320) < 25
    assert result.lane_width_pixels and result.lane_width_pixels > 200
    assert result.confidence > 0.5
    assert result.tracking_status is TrackingStatus.DETECTED


def test_detector_preserves_metadata_and_does_not_mutate_input():
    image = road()
    before = image.copy()
    result = LaneDetector().detect(frame(image, sequence=12, timestamp=55))
    assert np.array_equal(image, before)
    assert result.sequence == 12 and result.acquisition_timestamp_ns == 55
    assert result.source_id == "mock:lane" and result.timestamp_domain == "SYNTHETIC"


def test_detector_handles_dashed_and_colored_markings():
    result = LaneDetector().detect(frame(road(color=(0, 220, 220), dashed=True)))
    assert result.valid and result.has_lane


def test_detector_handles_curved_lane_geometry():
    result = LaneDetector().detect(frame(road(curved=True)))
    assert result.valid and result.has_lane
    assert result.curvature_pixels is not None or result.confidence > 0


def test_detector_handles_straight_boundaries_without_curvature_exception():
    result = LaneDetector().detect(frame(road(curved=False)))
    assert result.valid and result.has_lane
    assert result.curvature_pixels is None or np.isfinite(result.curvature_pixels)


@pytest.mark.parametrize("left,right", [(False, True), (True, False), (False, False)])
def test_missing_boundaries_are_explicit(left, right):
    result = LaneDetector().detect(frame(road(left=left, right=right)))
    if not left and not right:
        assert result.left_boundary is None and result.right_boundary is None and result.confidence == 0
    else:
        assert result.has_lane and result.lane_center_x is None


def test_low_confidence_result_does_not_fabricate_geometry():
    result = LaneDetector().detect(frame(np.zeros((480, 640, 3), np.uint8)))
    assert result.lane_center_x is None and result.lane_width_pixels is None and not result.valid is False
    assert result.confidence == 0


def test_candidate_obstacle_generation_is_observational_only():
    image = road()
    cv2.rectangle(image, (290, 320), (350, 380), (255, 255, 255), -1)
    result = LaneDetector().detect(frame(image))
    assert all(candidate.source == "classical_candidate" for candidate in result.obstacle_candidates)
    assert result.obstacle_candidates


def test_tracker_smooths_successive_results_and_preserves_source():
    detector = LaneDetector()
    tracker = LaneTracker()
    first = tracker.update(detector.detect(frame(road(), 1, 100)))
    second = tracker.update(detector.detect(frame(road(), 2, 200)))
    assert first.tracking_status is TrackingStatus.DETECTED
    assert second.tracking_status is TrackingStatus.SMOOTHED
    assert second.source_id == first.source_id


def test_tracker_predicts_for_bounded_missing_frames_then_resets():
    detector = LaneDetector()
    tracker = LaneTracker(LaneConfig(max_missing_frames=2))
    detected = tracker.update(detector.detect(frame(road(), 1, 100)))
    missing = detector.detect(frame(np.zeros((480, 640, 3), np.uint8), 2, 200))
    predicted = tracker.update(missing)
    assert predicted.tracking_status is TrackingStatus.PREDICTED and predicted.valid
    tracker.update(missing)
    lost = tracker.update(missing)
    assert lost.tracking_status is TrackingStatus.LOST and not lost.valid
    assert detected.left_boundary is not None


def test_tracker_resets_on_source_change_and_timestamp_regression():
    detector = LaneDetector()
    tracker = LaneTracker()
    first = tracker.update(detector.detect(frame(road(), 1, 200)))
    changed = replace(detector.detect(frame(road(), 2, 300)), source_id="mock:other")
    assert tracker.update(changed).tracking_status is TrackingStatus.DETECTED
    backwards = replace(detector.detect(frame(road(), 3, 100)), source_id="mock:other")
    assert tracker.update(backwards).tracking_status is TrackingStatus.INVALID
    assert first.valid


def test_tracker_does_not_keep_stale_lane_after_reset():
    detector = LaneDetector()
    tracker = LaneTracker(LaneConfig(max_missing_frames=0))
    tracker.update(detector.detect(frame(road())))
    result = tracker.update(detector.detect(frame(np.zeros((480, 640, 3), np.uint8), timestamp=2)))
    assert result.left_boundary is None and result.right_boundary is None


def test_invalid_frame_returns_invalid_perception_result():
    result = LaneDetector().detect(np.zeros((20, 20), np.uint8))
    assert not result.valid and result.tracking_status is TrackingStatus.INVALID
    assert result.reason


def test_visualization_is_non_mutating_and_draws_output():
    image = road()
    result = LaneDetector().detect(frame(image))
    output = render_debug(image, result)
    assert output.shape == image.shape and output.dtype == np.uint8
    assert np.any(output != image)


def test_visualization_rejects_non_bgr_image():
    with pytest.raises(ValueError):
        render_debug(np.zeros((20, 20), np.uint8), LaneDetector().detect(frame(road(20, 20))))


def test_lane_config_mapping_and_validation():
    config = LaneConfig.from_mapping({"roi": {"polygon": [[0, 1], [0.5, 0.5], [1, 1]]}, "max_missing_frames": 4})
    assert config.roi.polygon[1] == (0.5, 0.5) and config.max_missing_frames == 4
    with pytest.raises(LaneConfigurationError):
        LaneConfig.from_mapping({"unexpected": 1})


def test_custom_preprocessor_is_used():
    preprocessor = ImagePreprocessor(PreprocessingConfig(resize=(320, 240), threshold_mode="none"))
    result = LaneDetector(preprocessor=preprocessor).detect(frame(road()))
    assert result.image_size == (320, 240)
