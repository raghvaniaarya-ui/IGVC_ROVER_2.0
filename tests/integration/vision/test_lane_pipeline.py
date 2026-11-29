from pathlib import Path

import cv2
import numpy as np

from perception_core.contracts import ImageFrame
from perception_core.lane import LaneDetector, LaneTracker, TrackingStatus, render_debug


def _frame(sequence=1, timestamp=100):
    image = np.zeros((240, 320, 3), np.uint8)
    image[:] = (45, 45, 45)
    cv2.line(image, (55, 239), (135, 125), (255, 255, 255), 5)
    cv2.line(image, (265, 239), (185, 125), (255, 255, 255), 5)
    return ImageFrame(image, sequence, "replay:lane", "REPLAY", timestamp, "MEDIA_PTS", timestamp + 1, 0.1)


def test_lane_detector_tracker_visualization_integration(tmp_path: Path):
    detector = LaneDetector()
    tracker = LaneTracker()
    first = tracker.update(detector.detect(_frame()))
    second = tracker.update(detector.detect(_frame(2, 200)))
    assert first.valid and second.tracking_status is TrackingStatus.SMOOTHED
    output = render_debug(_frame().image, second)
    path = tmp_path / "lane_debug.png"
    assert cv2.imwrite(str(path), output) and path.stat().st_size > 0
    assert second.roi_mask is not None and second.lane_mask is not None
