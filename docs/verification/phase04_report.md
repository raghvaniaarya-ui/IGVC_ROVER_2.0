# Phase 04 — RPLIDAR A1M8 / LiDAR perception verification

Date: 2026-11-30 (Asia/Calcutta). The implementation is ROS-independent and
observational only; no motor, actuator, navigation, SLAM or Raspberry Pi code
was added.

## Implementation

`perception_core/lidar/` contains validated models, optional `rplidar` SDK
acquisition, filtering, processing, classical obstacle candidates, conservative
free-space and safety-zone status, JSON recording/replay, and an optional 2D
matplotlib viewer. Distances are millimetres; angles are degrees (0° forward,
90° left). Raw measurements are retained after filtering.

## Verification evidence

- Complete suite including Phase 02/03 regression: **PASS — 100 tests**.
- Synthetic LiDAR unit coverage: **PASS — 8 tests**, including model,
  validation, filtering, clustering, sectors, safety zones and replay.
- Existing camera mock pipeline: **PASS** (180 frames, motor output disabled).
- Existing recorded-video replay pipeline: **PASS** (30 frames, motor output
  disabled).
- COM5 enumeration: **PASS** (`CP210x` port present); one direct 115200 open and
  close: **PASS**, 0 idle bytes.
- SDK info/health: **PASS** using `rplidar 0.9.2`; model 24, firmware 1.29,
  hardware 7, health `Good (0)`.
- Initial live scan acquisition: **FAIL**. The SDK's default 1-second serial
  timeout produced `Wrong body size` while waiting for the first 5-byte
  measurement body. A protocol trace showed valid descriptor/body bytes when the
  timeout was 2 seconds.
- Correction: made `serial_timeout_s` configurable and defaulted it to 2.0 s;
  retained the standard SDK descriptor and checksum/measurement parser and added
  a 0.5 s A1 motor spin-up delay.
- Corrected live acquisition: **PASS** — 3 consecutive scans, 2 complete
  revolutions (355.56° and 356.91° spans), 112/145/152 valid measurements.
- Real dataset recording and offline replay: **PASS** — 3 scans replayed.
- 2D visualization sample: **PASS** — rendered from the second complete live
  scan to `data/captures/phase04/rplidar_com5_scan2.png`. This is a 2D planar
  sample, not 3D visualization.
- Motor/actuator output: **PASS — no motor-control interface exists and no
  movement commands were sent**. The LiDAR's own scan motor was not certified by
  this failed acquisition attempt.

Synthetic sample: `data/captures/phase04/synthetic_scan.json`; real sample:
`data/captures/phase04/rplidar_com5.json` (ignored media directory; manifests and
SHA-256 values are tracked in `phase04_samples.json` and
`phase04_hardware_probe.json`).

The synthetic processing benchmark measured 1,000 scans at approximately
**0.867 ms/scan (1,153 scans/sec)** on Windows Python 3.12.10. This is not a
Raspberry Pi benchmark.

## Limitations and pending work

The corrected scan path is hardware-verified for this sensor and USB-UART setup;
reconnect-after-disconnect was not exercised beyond guaranteed shutdown. The
first startup scan may be partial while the motor reaches speed. The matplotlib
artifact is a rendered 2D sample; an interactive GUI window was not required for
the bounded acceptance run. This phase does not claim object classification,
certified safety, mapping, SLAM, localization or Raspberry Pi performance.

## Git checkpoint

The Phase 04 commit/tag must only be created after the final diff review and
regression run. Existing `phase-02-approved` and `phase-03-approved` tags remain
unchanged.
