# Phase 05.02 — Logitech C270 camera integration

The `perception_core.camera` package composes the existing bounded
`CameraSource` with the existing Phase 03 `LaneDetector`; it does not replace
either approved implementation. `CameraPerceptionOutput` carries acquisition
timestamp, frame identity, resolution, health, lane geometry, confidence and
separate acquisition/processing/total latency. Receipt timestamps are checked
for monotonicity to reject stale frames. Excessive read duration and near-black
low-information frames are rejected before lane processing. `diagnostics.py` renders the approved
lane overlay with health, FPS, latency and confidence.

The pipeline is ROS-independent and observational. It has no motor, GPIO,
actuator or Raspberry Pi interfaces. Camera settings live in
`config/camera_phase05.yaml`; DirectShow is the verified Windows backend.
