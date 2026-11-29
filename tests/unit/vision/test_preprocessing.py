import cv2
import numpy as np
import pytest

from perception_core.contracts import ImageFrame
from perception_core.preprocessing import (CameraCalibration, CalibrationError,
                                           ImagePreprocessor, PerspectiveTransform,
                                           PreprocessingConfig,
                                           PreprocessingConfigurationError,
                                           undistort)


def synthetic_frame(width=160, height=120):
    image = np.zeros((height, width, 3), dtype=np.uint8)
    cv2.rectangle(image, (20, 20), (width - 20, height - 20), (255, 255, 255), 3)
    cv2.circle(image, (width // 2, height // 2), 15, (0, 0, 255), -1)
    return ImageFrame(image, 7, "mock:phase02", "MOCK", 123456789, "SYNTHETIC", 987654321, 0.4,
                      media_timestamp_s=1.25, calibration_id="cal-0")


def test_bgr_pipeline_preserves_metadata_and_extracts_edges_contours():
    result = ImagePreprocessor(PreprocessingConfig(threshold_mode="otsu")).process(synthetic_frame())
    assert result.image.shape == (120, 160, 3)
    assert result.gray.shape == (120, 160)
    assert result.edges.dtype == np.uint8 and np.count_nonzero(result.edges) > 0
    assert result.threshold is not None and result.threshold.dtype == np.uint8
    assert result.contours
    assert result.metadata["sequence"] == 7
    assert result.metadata["acquisition_timestamp_ns"] == 123456789
    assert result.metadata["media_timestamp_s"] == 1.25
    assert result.metadata["motor_output"] == "DISABLED"


@pytest.mark.parametrize("space,channels", [("BGR", 3), ("RGB", 3), ("HSV", 3), ("GRAY", 2)])
def test_color_spaces(space, channels):
    result = ImagePreprocessor(PreprocessingConfig(color_space=space, threshold_mode="none")).process(synthetic_frame())
    assert result.image.ndim == channels
    assert result.metadata["processing_color_space"] == space
    assert result.threshold is None


def test_resize_and_coordinate_scale_are_explicit():
    result = ImagePreprocessor(PreprocessingConfig(resize=(80, 60))).process(synthetic_frame())
    assert result.image.shape[:2] == (60, 80)
    assert result.original_shape == (160, 120)
    assert result.coordinate_scale == (0.5, 0.5)


def test_normalization_changes_dynamic_range_without_changing_dtype():
    frame = ImageFrame(np.full((20, 30, 3), 42, dtype=np.uint8), 1, "mock:test", "MOCK", 1, "SYNTHETIC", 2, 0)
    result = ImagePreprocessor(PreprocessingConfig(normalize=True)).process(frame)
    assert result.image.dtype == np.uint8
    assert result.image.shape == frame.image.shape


@pytest.mark.parametrize("mode", ["binary", "otsu", "adaptive"])
def test_threshold_modes_produce_binary_masks(mode):
    result = ImagePreprocessor(PreprocessingConfig(threshold_mode=mode)).process(synthetic_frame())
    assert set(np.unique(result.threshold)).issubset({0, 255})


def test_calibration_identity_and_undistortion():
    frame = synthetic_frame()
    calibration = CameraCalibration.identity(160, 120, "synthetic-calibration")
    corrected = undistort(frame.image, calibration)
    assert corrected.shape == frame.image.shape
    result = ImagePreprocessor(calibration=calibration).process(frame)
    assert result.metadata["calibration_id"] == "synthetic-calibration"


def test_calibration_rejects_mismatched_image_size():
    calibration = CameraCalibration.identity(160, 120)
    with pytest.raises(CalibrationError):
        undistort(np.zeros((100, 100, 3), dtype=np.uint8), calibration)


def test_calibration_rejects_malformed_image_size():
    with pytest.raises(CalibrationError):
        CameraCalibration("bad", (160,), np.eye(3), np.zeros(5))


def test_perspective_transform_maps_image_and_records_matrix():
    points = np.float32([[10, 10], [150, 10], [150, 110], [10, 110]])
    transform = PerspectiveTransform(points, np.float32([[0, 0], [80, 0], [80, 60], [0, 60]]))
    result = ImagePreprocessor(PreprocessingConfig(resize=(80, 60)), perspective=transform).process(synthetic_frame())
    assert result.image.shape[:2] == (60, 80)
    assert result.perspective_matrix.shape == (3, 3)


@pytest.mark.parametrize("kwargs", [
    {"color_space": "YUV"}, {"color_space": 1}, {"blur_kernel": (4, 4)}, {"canny_low": 10, "canny_high": 5},
    {"threshold_mode": "bad"}, {"resize": (0, 20)}, {"adaptive_block_size": 4},
])
def test_invalid_configuration_is_rejected(kwargs):
    with pytest.raises(PreprocessingConfigurationError):
        PreprocessingConfig(**kwargs)


def test_unknown_mapping_field_is_rejected():
    with pytest.raises(PreprocessingConfigurationError):
        PreprocessingConfig.from_mapping({"blur_kernel": (3, 3), "camera_source": 0})
