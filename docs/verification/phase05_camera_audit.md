# Phase 05.02 second-stage engineering audit

Date: 2026-11-30. Scope was limited to the temporary clone
`C:\Users\raghv\phase05_work\IGVC_ROVER_2.0`; the official repository was not
modified.

## Latency investigation

The 3.205-second maximum in the bounded 300-frame audit came from camera
acquisition, not lane processing or diagnostic output:

| stage | mean | P95 | P99 | max |
|---|---:|---:|---:|---:|
| acquisition/read | 25.93 ms | 19.85 ms | 36.23 ms | **3205.00 ms** |
| lane processing | 22.41 ms | 31.78 ms | 37.84 ms | 42.30 ms |
| total | 48.34 ms | 50.23 ms | 58.74 ms | **3205.00 ms** |

Receipt gaps reached 94 ms, while processing stayed below 43 ms. This isolates
the outlier to the camera/DirectShow/OS scheduling path. No disk write or
diagnostic rendering occurs in `CameraPerceptionPipeline.read()`.

Safeguards added: measured frame read duration is now included in acquisition
latency; frames whose acquisition exceeds `stale_after_s` (1.0 s), whose receipt
timestamp is stale, or whose grayscale standard deviation is below
`min_frame_std` (1.0) are rejected before lane processing.

## Detection failure classification

The same physical 300-frame run produced 277 successful two-boundary detections
and 22 unsuccessful outputs:

- 20 low-information near-black frames (saved audit samples had mean intensity
  2.0 and zero grayscale standard deviation); now explicitly reported as
  `low-information frame`.
- 1 frame rejected because acquisition exceeded the 1-second stale limit.
- 1 valid-information frame with no usable lane geometry, conservatively left
  undetected.

No left-only or right-only detections occurred in this run. The raw frame count,
failures and latency values were not hidden or removed from the statistics.

## Phase 03 regression review

The only Phase 03 implementation change is the curvature guard in
`perception_core/lane/detector.py`. The old code added two optional curvature
values directly; a straight boundary returned `None`, causing `TypeError` on
real frames. The new code averages curvature only when both values exist and
otherwise reports `None`. A regression test was added. Existing Phase 03 lane,
tracker, ROI, visualization and integration tests remain passing.

## Test and delivery status

- Complete suite: **107 passed**.
- Phase 02/03 regression: **PASS**.
- Physical camera: **PASS** for acquisition and 277/300 two-boundary outputs.
- Lighting/reflection/obstruction/curved-boundary controlled variants: **NOT
  RUN**; they require deliberate physical scene changes.
- Motors, actuators, battery, GPIO, Raspberry Pi and ROS: **NOT CONNECTED**.
- Git: no commit, tag or push; temporary clone has only local changes.

Acceptance: **B — Conditionally ready**, pending controlled lighting and
occlusion tests plus investigation of the 3.2-second DirectShow acquisition
stall before official Phase 05.02 approval.
