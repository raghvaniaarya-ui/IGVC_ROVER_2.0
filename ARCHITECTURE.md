# Software architecture

## Scope and baseline

Current implementation: Phase 01 adds portable acquisition, strict vision configuration, recording, metrics and debug UI; Phase 02 adds the ROS-independent preprocessing and calibration core; Phase 03 adds the observational lane and road-perception core. No downstream recognition/navigation, ROS operational package or motor firmware is implemented. Track A installation is user-deferred; available-camera evidence is distinct from Logitech verification. The original Phase 00 design below remains the baseline.

Phase 00 records the approved design and reserves modules. It implements no autonomy, vision algorithm, driver, operational ROS node or motor firmware. Hardware is provisional. Target: Ubuntu 24.04 LTS arm64 on Raspberry Pi 5, ROS 2 Jazzy, Gazebo Harmonic, ros2_control, Python and C/C++.

Track A delivers robotics on Linux. Track B delivers ROS-independent vision on Windows in an isolated, compatibility-checked environment. ROS adapters import the core; the core never imports ROS. Both tracks use shared timing, calibration, validity and uncertainty contracts.

## Data and command paths

```mermaid
flowchart TD
  S[Sensor HAL and adapters] --> L[Localization]
  S --> P[Portable perception and ROS adapters]
  P --> M[Mission executive]
  L --> N[Nav2 navigation]
  M --> N
  N --> A[Command arbiter]
  A --> C[Collision monitor]
  C --> G[Independent safety supervisor and final gate]
  G --> R[ros2_control]
  R --> U[MCU wheel control and watchdogs]
  U --> D[Verified drivers and motors]
  G -. fresh permit .-> U
  E[Independent emergency stop] --> I[Electrical actuator inhibit]
  I --> D
```

The arbiter selects one explicitly enabled source. Navigation, manual control and recovery never command hardware directly. The supervisor checks original intent freshness, candidate freshness, sensing, state estimation and hardware readiness. Downstream restamping cannot renew expired upstream intent. Only the safe output reaches the drive controller. MCU permit expiry is independent of drive-command expiry.

## Reserved ROS packages

| Package | Responsibility | Main language |
|---|---|---|
| aegis_interfaces | Shared messages, actions, services and enums | ROS IDL |
| aegis_description | URDF/Xacro, wheel/suspension joints, transforms and collision geometry | Xacro/config |
| aegis_hardware | HAL, ros2_control plugin, physical/mock backends and transport | C++ |
| aegis_sensors | Verified camera/lidar driver wrappers, IMU/ultrasonic acquisition | C++/Python |
| aegis_control | Command arbitration, adapters and controller configuration | C++/Python |
| aegis_safety | Separate-process readiness, command gate, faults and permits | C++ |
| aegis_localization | Encoder/IMU fusion, mapping/localization and TF authority | Config/adapters |
| aegis_perception | ROS adapters for portable Track B observations | Python/C++ |
| aegis_navigation | Nav2 costmaps, planners/controllers and bounded recovery | Config/plugins |
| aegis_mission | Mission state machine, route graph and task sequencing | Python/C++ |
| aegis_manipulation | Gripper operations, interlocks and grasp verification | Python/C++ |
| aegis_simulation | Gazebo, ros_gz, control integration and synthetic sensors | Config/plugins |
| aegis_diagnostics | Health, resource budgets and structured events | Python/C++ |
| aegis_bringup | Explicit backend composition, lifecycle and readiness | Launch/config |
| aegis_test_support | Deterministic fakes, replay and fault injection | Python/C++ |

Phase 00 package folders contain responsibility notes only. Build metadata and executable behavior start later. Nav2, robot_localization, SLAM Toolbox/AMCL and driver versions must be checked on Jazzy/arm64. No dependency is claimed locally verified by this design.

## Navigation without assumed lanes/maps

An explicit relative/semantic mission goal is required. Encoder/IMU fusion supplies local continuous motion. Online lidar mapping or local obstacle representations support navigation; mapping and route semantics remain separate. A saved map is an optional capability only when rules/conditions permit. Obstacles are observed rather than predeclared. Unseen space and unsupported vision free-space classifications are not proven safe.

Six-wheel skid steering is a hypothesis until ADR-007 is resolved. Verify slip, wheel geometry and effective track width before tuning standard controllers. Preserve full roll/pitch even when planning is planar. A planar lidar alone does not establish drop-off detection, overhead clearance or terrain traversability.

## HAL and MCU boundary

HAL lifecycle: configure, activate, read, write, stop, deactivate. Activation does not grant motion. Mock, sim, replay and hardware have explicit provenance; replay never loads an actuator-writing backend.

The MCU captures encoders, regulates wheel speed, bounds output, validates commands and enforces independent command/permit expiry using local monotonic time. Host failure and MCU reboot cannot preserve actuation. The Cytron RP2350 is a candidate, not a verified six-motor solution. Encoder capture, driver output, gripper and acquisition resources require a verified allocation. The [protocol](docs/interfaces/controller_protocol.md) is proposed project firmware, not an assumed manufacturer interface.

## Safety

States: BOOT, DISARMED, ARMED_IDLE, ACTIVE, PAUSED, FAULT_LATCHED, ESTOP_LATCHED. Unknown emergency-stop state, missing required safety inputs and stale permits inhibit motion. Release, watchdog fault, reboot and reconnect never silently rearm. Dynamic-obstacle PAUSED may resume after a defined clear interval; latched faults require deliberate reset and rearming.

Host freshness checking, ros2_control timeout and MCU command/permit watchdogs are separate timing defenses. Safety runs separately from mission/navigation. Nav2 Collision Monitor is an additional software layer, not a certified hardware emergency stop.

The electrical emergency stop must inhibit hazardous actuator energy without ROS/Linux/communication. Its circuit is unresolved (ADR-011). Power removal or zero PWM does not prove safe incline holding (ADR-012). Define controlled stop, emergency stop, brake/coast/hold and payload retention using verified mechanics/electrics. Timeout budgets are not physical stopping distances. No physical speed, tilt or timing limit is approved by these templates.

## Frames and timing

Use REP 103 SI units and x-forward/y-left/z-up body axes. Optical axes are z-forward/x-right/y-down. Main chain: map -> odom -> base_link -> sensor/joint links. Local estimator owns odom -> base_link; exactly one map/localization source owns map -> odom. Disable duplicate wheel-odometry TF. Extrinsics require calibration; unsensed suspension joints are not claimed observed.

Use acquisition timestamps and calibrated covariance. Unknown orientation is explicitly unavailable; gravity handling is configured. ROS time supports sim/replay; watchdogs use monotonic elapsed time with documented clock-domain conversion. See [ROS contracts](docs/interfaces/ros_contracts.md).

## Portable vision

Core modules cover live USB/recorded input, calibration, preprocessing, free-space/traversability, traffic, QR/AprilTag, objects, parking and dynamic observations. Contracts include time, source, calibration, frame, validity and uncertainty. Metric geometry is produced only when observable and calibrated. Monocular depth, known sign size and confirmed grasp are never assumed.

Windows capture, Linux V4L2 and ROS subscriptions are adapters. Algorithms consume supplied images/metadata with no device discovery, GUI or ROS dependency. Model retrieval at import or mission runtime is forbidden. Optional assets must be local, versioned and checksummed. See [vision contracts](docs/interfaces/perception_contracts.md).

## Simulation/configuration/deployment

Gazebo uses the shared description and a verified control integration. Begin with a labeled simplified chassis; suspension/contact fidelity is qualified later. Synthetic interfaces match sensor contracts. Ground truth is evaluation-only. Seeded PoC scenarios precede Finale structures.

All Phase 00 YAML profiles are non-launchable, non-actuating and device-disconnected; unknown physical fields are null. The structural validator is not a runtime loader. See [configuration contract](docs/interfaces/configuration.md).

Future onboard cold boot starts disarmed and requires no internet, workstation, cloud inference or online models. Test bounded retry/cancellation, thermal/resource budgets and local storage. Logs include timestamp, monotonic elapsed time, run ID, backend, phase, source/config hash, component, severity, event code and state transition. Diagnostics never grant motion authority.

Evidence classes DOCUMENT, MOCK, SIMULATION, REPLAY and PHYSICAL remain distinct. Runtime tests remain NOT RUN in Phase 00. Documentation cannot establish build compatibility, simulator fidelity or Pi performance.

## Primary references checked during planning, 2026-11-26

- [ROS target platforms and language baselines](https://raw.githubusercontent.com/ros-infrastructure/rep/master/rep-2000.rst).
- [Gazebo Jazzy/Harmonic pairing](https://gazebosim.org/docs/harmonic/ros_installation/).
- [Jazzy differential-drive controller](https://control.ros.org/jazzy/doc/ros2_controllers/diff_drive_controller/doc/userdoc.html).
- [Cytron four-channel controller and revisions](https://www.cytron.io/p-motion-2350-pro).
- [SLAMTEC ROS 2 C1 support; Jazzy build still unverified](https://github.com/Slamtec/sllidar_ros2).
- [REP 103](https://raw.githubusercontent.com/ros-infrastructure/rep/master/rep-0103.rst), [REP 105](https://raw.githubusercontent.com/ros-infrastructure/rep/master/rep-0105.rst).
- [Nav2 Collision Monitor limitations](https://raw.githubusercontent.com/ros-navigation/navigation2/jazzy/nav2_collision_monitor/README.md).

Some documentation endpoints returned access denial/404; accessible official source repositories were used. References support design choices, not physical or local execution claims.
