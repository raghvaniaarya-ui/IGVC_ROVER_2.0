# Phase 03 lane perception

This package provides software-only lane and road perception. `LaneDetector` consumes an existing `ImageFrame` or BGR array, delegates image operations to Phase 02, applies a normalized ROI and returns an observational `PerceptionResult`. `LaneTracker` smooths detections and expires stale data. `render_debug` produces a copy with ROI, boundaries, centerline and candidate obstacles.

Lane geometry is expressed in image pixels. A candidate obstacle is only a classical-vision observation; it is not a semantic detection, collision decision or motor command. The package has no ROS, serial, camera-open or actuator dependency.
