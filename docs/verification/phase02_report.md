# Phase 02 — Computer Vision Core Verification Report

Date: 2026-11-29 (Asia/Calcutta)
Revision before Phase 02 work: `3508c3d` on `main`
Evidence classes used: MOCK and REPLAY. No physical camera, motor, ROS or Raspberry Pi access was used.

## Scope completed

- Reusable `ImagePreprocessor` with explicit operation order and type hints.
- Configurable resize, normalization, BGR/RGB/GRAY/HSV output, Gaussian blur, Canny edges, binary/Otsu/adaptive thresholding and contour retrieval.
- `CameraCalibration` with intrinsic matrix, distortion coefficients, image-size checking and explicit invalid-calibration rejection.
- `PerspectiveTransform` with validated four-point mappings and returned homography.
- `ProcessedFrame` preserving source, sequence, acquisition timestamp, timestamp domain, media timestamp, calibration ID, frame ID and motor-disabled provenance.
- Structured logging hook and bounded error handling through validation exceptions.
- Deterministic synthetic sample images and tracked manifest.

## Files added or modified

Added:

- `perception_core/preprocessing/__init__.py`
- `perception_core/preprocessing/config.py`
- `perception_core/preprocessing/calibration.py`
- `perception_core/preprocessing/core.py`
- `tests/unit/vision/test_preprocessing.py`
- `tools/generate_phase02_samples.py`
- `docs/verification/phase02_samples.json`
- `docs/verification/phase02_report.md`

Modified:

- `perception_core/preprocessing/README.md`
- `DEVELOPMENT_LOG.md`

Generated sample PNGs are under ignored `data/captures/phase02/`; no raw media is tracked.

## Verification results

| Check | Result | Evidence |
|---|---|---|
| Complete automated suite | PASS — 69 passed in 0.91 s | `.venv-win` Python 3.12.10 |
| Synthetic preprocessing tests | PASS — 20 new tests included in suite | `tests/unit/vision/test_preprocessing.py` |
| Mock acquisition pipeline | PASS — 60 frames, 640×480, 28.60 FPS | `data/runs/phase02_mock.json` |
| Recorded replay pipeline | PASS — 60 frames, 640×480, 28.82 FPS | `data/runs/phase02_replay.json` |
| Motor output | PASS — explicitly `DISABLED` in both reports | pipeline reports |
| Sample artifact generation | PASS — five PNG outputs and checksums | `docs/verification/phase02_samples.json` |
| Sample artifact visual inspection | PASS — edges show synthetic border/path/text geometry | `data/captures/phase02/edges.png` |
| Host benchmark | PASS — 0.958 ms/frame, 1043 FPS for configured synthetic workload | 100-frame local benchmark |

The host benchmark measures this Windows computer only. It does not establish Raspberry Pi throughput, camera exposure latency, calibration accuracy or field performance.

## Known limitations and pending dependencies

- Intrinsics are accepted and applied only when supplied; no physical camera calibration was performed.
- Perspective mapping requires caller-provided correspondences; no arena geometry is assumed.
- Thresholds and blur/Canny settings are configurable defaults, not competition-tuned values.
- Contours and edges are image derivatives, not obstacle, free-space, terrain or traffic decisions.
- Logitech identity and Linux/V4L2 behavior remain unverified.
- ROS 2, Gazebo, RPLIDAR, motor control, safety hardware, navigation and Phase 03 object/obstacle algorithms remain outside this phase.
- No physical actuators were connected or commanded.

## Phase boundary

Phase 02 is complete for the approved ROS-independent computer-vision core scope. Phase 03 has not started. Further work requires separate approval.

## Final independent review update — 2026-11-29

The review found and corrected two input-validation defects: non-string `color_space` and malformed calibration `image_size` now raise the documented module exceptions. Final verification after those fixes: **71 tests passed in 0.90 s**, mock and replay remained PASS with `motor_output: DISABLED`, `git diff --check` passed, and the 100-frame host benchmark measured **0.886 ms/frame (1129 FPS)**. No commit was created.
