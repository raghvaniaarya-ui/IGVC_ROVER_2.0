# Phase 02 preprocessing

`ImagePreprocessor` is a ROS-independent, deterministic image-processing core. It accepts an existing `ImageFrame` or a validated uint8 BGR array and returns `ProcessedFrame` with source metadata, timestamp provenance, coordinate scaling, grayscale/edge/threshold derivatives and contours.

The fixed operation order is:

1. Optional calibrated undistortion.
2. Optional perspective warp or resize.
3. Optional min/max normalization.
4. BGR/RGB/GRAY/HSV output conversion.
5. Grayscale conversion, Gaussian blur and Canny edges.
6. Optional binary, Otsu or adaptive thresholding.
7. Configurable contour extraction.

`PreprocessingConfig`, `CameraCalibration` and `PerspectiveTransform` reject invalid values early. Intrinsics and distortion are never invented: callers must provide a calibration object, and calibration/image sizes must match. The pipeline never opens devices, imports ROS, downloads models or enables motors.

Example:

```python
from perception_core.preprocessing import ImagePreprocessor, PreprocessingConfig

pipeline = ImagePreprocessor(PreprocessingConfig(
    resize=(320, 240), color_space="BGR", threshold_mode="otsu"))
processed = pipeline.process(image_frame)
```

Synthetic sample outputs are generated with `python -B tools/generate_phase02_samples.py`; the tracked manifest is [phase02_samples.json](../../docs/verification/phase02_samples.json). See the [portable contract](../../docs/interfaces/perception_contracts.md) for downstream observation semantics.
