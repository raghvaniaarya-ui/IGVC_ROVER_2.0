# Phase 04 — LiDAR perception core

The ROS-independent `perception_core.lidar` package models RPLIDAR A1M8 scans in
millimetres and degrees (0° forward, 90° left). It separates lazy hardware
acquisition (`acquisition.py`) from deterministic processing, clustering,
free-space and safety-zone observation. Raw measurements are retained on every
filtered scan. `recording.py` stores JSON datasets for replay without hardware;
`visualization.py` is an optional 2D matplotlib viewer only. No module imports
ROS or exposes motor/actuator commands. The `rplidar` SDK is an optional isolated
environment dependency and uses the A1's 115200 baud default.
The acquisition adapter waits 0.5 seconds after the SDK releases DTR to allow
the A1M8 motor to reach stable speed before the SDK's standard scan descriptor
parser runs; this addresses the observed first-response body truncation without
changing packet sizes or protocol constants.
The serial read timeout is configurable and defaults to 2 seconds so a slow
first measurement packet is not truncated by the SDK's one-second default.

Run synthetic/replay tests with:

```text
.\.venv-win\Scripts\python.exe -B -m pytest -q
```

Install optional hardware support only inside `.venv-win`:

```text
.\.venv-win\Scripts\python.exe -m pip install -e ".[lidar]"
```

Hardware verification is PASS only when COM5 responds to SDK info/health and
continuous scans. Device Manager presence alone is not evidence.
