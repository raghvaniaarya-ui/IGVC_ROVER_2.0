# Phase 05.02 camera integration

`CameraPerceptionPipeline` composes the approved `CameraSource` lifecycle with
the approved Phase 03 `LaneDetector`. It preserves frame timestamps, source and
backend metadata, rejects stale receipt timestamps, reports disconnect/reconnect
states, and returns a structured `CameraPerceptionOutput`. `diagnostics.py`
renders the existing lane overlay plus health/FPS/latency/confidence text.

The pipeline is observational only: it contains no ROS, motor, GPIO or actuator
interfaces. Real camera evidence must be recorded separately from synthetic and
video replay evidence.
