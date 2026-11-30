# Phase 05.02 final validation — temporary clone

Scope: `C:\Users\raghv\phase05_work\IGVC_ROVER_2.0` only. The official
repository was not modified. Date: 2026-11-30.

## Physical validation matrix

Each condition used the actual Logitech C270 through DirectShow at 1280×720,
300 loop iterations, fixed camera placement, and motor output disabled. A frame
is a success only when both boundaries are present with positive confidence.

| Condition | Success | Low-confidence | No boundary | Stale/acquisition | Mean confidence | P95 | P99 | Max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bright lighting | 296 | 3 | 0 | 1 | 0.558 | 53.14 ms | 57.07 ms | 2863.06 ms |
| Low lighting | 269 | 15 | 15 | 1 | 0.573 | 78.28 ms | 285.93 ms | 2500.64 ms |
| Floor reflection | 299 | 0 | 0 | 1 | 0.513 | 56.00 ms | 59.83 ms | 2441.31 ms |
| Partial obstruction | 299 | 0 | 0 | 1 | 0.516 | 55.76 ms | 59.26 ms | 2588.91 ms |
| Curved boundaries | 0 | 299 | 0 | 1 | 0.000 | 88.98 ms | 107.67 ms | 2958.80 ms |

The curved-boundary run produced both boundary candidates but zero confidence,
which is correctly treated as unsuccessful rather than silently accepted.

## Negative-ground-truth run

With tape removed/hidden and the camera viewing plain floor, there were **0
false lane detections in 299 camera-valid frames**. One frame was rejected by
the acquisition-stale guard. This is evidence for this specific plain-floor
scene only; it is not a general false-positive guarantee.

## Accounting reconciliation

The prior `277 + 22 = 299` discrepancy came from counting only lane outcomes.
The omitted output was a camera acquisition/reconnect status row. The raw trace
now contains exactly 300 indexed rows for each run, including non-frame statuses.

## Blocking acquisition and watchdog conclusion

Stage-level traces put every multi-second maximum in camera acquisition; lane
processing stayed below 304 ms in the tested low-light run and below 80 ms in
the other conditions. A thread-based non-blocking wrapper was evaluated, but it
could not kill a native DirectShow open/read that remained blocked; leaving it in
the production path would permit duplicate/leaked opens. It was removed.

The retained safeguards reject stale receipt timestamps, acquisition duration
over 1 second, and near-black frames before lane processing. A true hard
watchdog requires a killable process boundary around the native camera owner and
is a remaining engineering task.

## Phase 03 protection

The curvature fix is limited to `perception_core/lane/detector.py`: the original
code added optional curvature values directly and raised `TypeError` when either
was `None`. The fix reports curvature only when both values exist. The added
regression test and all prior Phase 03 tests pass.

## Final tests and delivery

- Complete suite: **107 passed**.
- `git diff --check`: **PASS**.
- Motors, GPIO, battery, Raspberry Pi, ROS and actuators: **not connected**.
- No commit, push or tag was created.

Acceptance: **B — Conditionally ready**. Required before official approval:
implement a process-boundary watchdog/recovery design and repeat the physical
matrix after that change, especially curved-boundary handling and low-light
performance.
