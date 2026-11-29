# AegisDrive

Six-wheel rocker-bogie Intelligent Ground Vehicle software project for RoboFest Gujarat 6.0 IGVC.

**Phase 03: ROS-independent lane and road-perception core implemented.** Phase 01 acquisition and Phase 02 preprocessing foundations remain intact. Track A installation is user-deferred. No robot runtime, operational firmware, model or ROS package manifest is implemented. The available camera was tested; Logitech identity and other robot hardware remain unverified. See the [Phase 03 report](docs/verification/phase03_report.md).

## Priorities and baseline

Prioritize straight navigation/accurate stopping, ramp/uneven terrain, static obstacle avoidance/path recovery, traffic sign/signal recognition and controlled parking. Finale work and optional reinforcement learning must not delay PoC. Guiding lines, predefined maps and known obstacle positions are not assumed.

- Onboard: Raspberry Pi 5, Ubuntu Server 24.04 LTS arm64 and ROS 2 Jazzy, subject to verification.
- Simulation: Gazebo Harmonic, primarily on the development computer.
- Track A: Linux, Python 3.12 baseline and C/C++ (project ROS C++17 baseline).
- Track B: isolated Windows vision development, Logitech USB webcam and recorded input, with ROS-independent algorithms.

Windows `.venv-win/` uses Python 3.14.7 with verified OpenCV/NumPy/PyYAML/pytest wheels and automated tests. Python 3.12 is not installed on this Windows host and remains the preferred Linux baseline; Linux compatibility is NOT RUN. See [vision usage](perception_core/README.md) and the [Windows dependency lock](requirements/windows-phase01.lock.txt).

## Project guide

- [Agent rules](AGENTS.md), [requirements](REQUIREMENTS.md), [architecture](ARCHITECTURE.md).
- [Phased plans](PLANS.md), [hardware](HARDWARE.md), [test plan](TEST_PLAN.md), [development log](DEVELOPMENT_LOG.md).
- [Decisions](docs/decisions/register.yaml), [traceability matrix](docs/verification/requirements_to_tests.csv), [test catalog](docs/verification/test_catalog.yaml).
- [ROS contracts](docs/interfaces/ros_contracts.md), [sensor contracts](docs/interfaces/sensors.md), [MCU protocol](docs/interfaces/controller_protocol.md), [vision contracts](docs/interfaces/perception_contracts.md), [configuration](docs/interfaces/configuration.md).
- [Inspection](docs/verification/environment_2026-11-26.md), [competition assumptions](docs/competition/README.md).

`perception_core/` implements acquisition/debug foundations, the Phase 02 preprocessing core and the Phase 03 lane/road perception core; recognition, localization and navigation remain reserved. ROS, firmware and simulation directories remain non-operational reservations. `config/vision.yaml` configures camera-only functionality, defaulting to mock input with motor output disabled. Original robot profiles remain disabled. Tests use synthetic images, mock input and local video; media stay local under ignored data directories.

Future `.venv-win/` and `.venv-linux/` environments stay separate; never share their binaries or site-packages. No bootstrap/deployment command is included in Phase 00.

## Run Phase 01

From E:\IGVC_ROVER, using the isolated Windows environment:

```text
.\.venv-win\Scripts\python.exe -B -m pytest -q
.\.venv-win\Scripts\python.exe -B -m perception_core --mode mock
.\.venv-win\Scripts\python.exe -B -m perception_core --mode camera --source 0 --backend dshow
```

Camera access is explicitly camera-only. Q quits; S saves; R toggles recording; P pauses preview while acquisition/recording continue; H toggles help. Source 0 is a tested index, not a verified Logitech model. DirectShow works on this host; MSMF timed out. See [usage/timing](perception_core/README.md).

Phase 00 audit/report files remain historical baseline artifacts, not current runtime regression checks. ROS/robot/terrain tests remain NOT RUN. Phase 01 retains documented Linux/Logitech blockers; Phase 02 and the software-only Phase 03 lane/road scope are complete. Phase 04 is not authorized.
