# Phase 05.02 — Logitech C270 integration report

Date: 2026-11-30 (Asia/Calcutta). This report separates automated, synthetic,
replay and physical evidence.

## Baseline and software changes

- Phase 04 checkout: `a1dbf41` / `phase-04-approved`.
- Baseline before Phase 05 changes: **100 tests passed**.
- Added camera configuration, structured camera/lane output, integrated
  pipeline, diagnostics/performance window, unit tests and a bounded physical
  probe.
- Corrected an existing Phase 03 lane-detector edge case: two straight
  boundaries could raise `TypeError` when curvature was absent. Curvature is
  now reported only when both estimates exist; lane geometry remains intact.

## Verification

- Automated regression plus Phase 05 tests: **PASS — 105 tests**.
- Synthetic/injected camera lifecycle tests: **PASS** (configuration,
  disconnect status, stale-frame contract and diagnostic metrics).
- Physical camera: **PASS** — Windows DirectShow, `Logi C270 HD WebCam`,
  VID `046D`, PID `0825`, 1280×720, 300 valid frames, 0 drops.
- Physical lane processing: **PASS as observational output** — 278/300 live
  frames produced lane geometry, and the saved diagnostic visibly shows both
  black tape boundaries on the tiled floor. No claim is made that every
  detected contour is a competition lane boundary.
- Physical performance: 19.69 delivered frames/sec over 300 frames; mean
  end-to-end latency 49.99 ms, P50 37.79 ms, P95 50.18 ms, P99 56.52 ms,
  maximum 3744.05 ms. Frame drops: 0. The maximum is an observed outlier and
  requires further driver/system scheduling investigation.
- Mock and recorded-video regression pipelines remain covered by the existing
  suite; motor output remained disabled.

Diagnostic artifact (ignored media): `data/captures/phase05_camera_diagnostic.png`.

## Conditions not claimed

Bright/low/uneven lighting, reflections, partial occlusion and curved physical
boundaries were not independently controlled during this run and are **NOT
RUN**. Camera index-to-device mapping remains an OS discovery result; the Logi
USB VID/PID was independently observed, while OpenCV index mapping is not a
permanent guarantee.

No motors, battery, drivers, GPIO, Raspberry Pi, ROS, SLAM, navigation or
actuators were connected or activated. No commit, tag or push was performed.
