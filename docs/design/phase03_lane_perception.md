# Phase 03 Engineering Design — Lane and Road Perception

Phase 03 is a ROS-independent observational perception layer. It consumes an `ImageFrame` or a validated BGR array and uses the Phase 02 `ImagePreprocessor` for image operations. It never opens a device, publishes ROS messages, commands motors or grants navigation authority.

## Data flow

```text
ImageFrame
   |
Phase 02 ImagePreprocessor
   |
normalized ROI mask -> HSV/color mask + Canny edges
   |
Hough line candidates -> left/right polynomial boundaries
   |
lane geometry + conservative candidate obstacles + road features
   |
timestamped PerceptionResult -> bounded LaneTracker -> debug renderer
```

## Components

- `ROIConfig` and `ROIMask`: normalized polygon coordinates, resolution-independent masks and input validation.
- `LaneConfig`: color profiles, Hough settings, geometry limits, obstacle-candidate limits and tracking smoothing.
- `LaneDetector`: Phase 02 preprocessing, color/edge fusion, Hough candidates, polynomial fits and geometry validity checks.
- `LaneTracker`: source/frame association, timestamp monotonicity, smoothing, bounded prediction and reset.
- `PerceptionResult`: observational lane geometry, confidence, timestamps, road features, candidate obstacles and debug masks.
- `render_debug`: non-mutating overlay of ROI, boundaries, centerline and candidate boxes.

Lane boundaries use pixel coordinates and a polynomial `x(y) = ay² + by + c`. Curvature is reported in pixel geometry only; no world-scale or vehicle command is inferred. A single detected boundary never fabricates lane center or width. Candidate obstacles are classical image candidates only and must not be treated as confirmed semantic objects.

## Safety and limitations

All outputs retain source and acquisition metadata and explicitly preserve `motor_output: DISABLED`. Low-confidence or missing detections are represented as `None`, `INVALID`, `PREDICTED` or `LOST`; stale tracking expires after a configurable number of frames. Camera calibration, physical lane geometry, lighting robustness and Raspberry Pi throughput require later validation.
