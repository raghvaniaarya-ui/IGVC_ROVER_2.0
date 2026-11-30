# Development log

## 2026-11-26 — Read-only inspection (Asia/Calcutta)

Workspace E:\IGVC_ROVER was empty and not a Git repository. Windows 10 Pro 22H2/x64, PowerShell 7.6.9, Python 3.14.7 and available developer libraries were inspected. ROS/build tools were not found on PATH. CIM/WSL inspection returned access denied; exact RAM/model and WSL readiness remain unknown. Some upstream documentation URLs returned access denial/404; accessible official repositories supplied reference material. Full observations: [environment record](docs/verification/environment_2026-11-26.md).

No files, system packages, hardware or actuators were changed by inspection. Software imports are not hardware verification.

## 2026-11-26 — Phase 00 approved with amendments

User approved documentation/scaffold, local Git initialization and a commit only if identity was already configured. Added coordinated Track A robotics and Track B portable Windows vision. Prioritized five PoC tasks. Retained all hardware unknowns and prohibited installation, hardware connection, actuation, operational firmware and model downloads. Phase 01 is not authorized.

Approval-time recheck found no existing files. Git name/email queries returned no configured values. No identity was invented.

## 2026-11-26 — Authoring and implementation

The first batched authoring command failed before process creation with Windows CreateProcessAsUserW error 206 (command length exceeded). It created no files. Switched to smaller exclusive-creation batches and patches. This error is recorded rather than hidden.

Created root documents, proposed interfaces, 27 decision records (23 OPEN, four APPROVED_DESIGN), 43 requirement mappings and 44 planned test definitions. Reserved 15 ROS packages and ten vision module folders with documentation only. Added five disabled YAML templates with null physical values. No pre-existing project file was overwritten; the workspace was empty before creation.

The test catalog contains definitions, not execution results. Physical specifications, model assets, calibration and pin assignments remain absent/unverified. Actual validation and Git outcomes are appended below after execution.

## 2026-11-26 — Validation and Git outcome

`python -B tools/validate_phase00.py` returned PASS: scaffold, complete traceability, decision references, YAML safety invariants, local links, phase gates and tool syntax. Twelve in-memory negative configuration probes passed, including enabled actuation/device access, disabled watchdog, unverified physical data, replay coupling and duplicate YAML keys. These are DOCUMENT checks only.

`git init --initial-branch=main` succeeded. Existing user.name/user.email and author/committer environment identities are absent. Initial commit is BLOCKED by missing configured identity; no identity is invented and no commit is attempted. Project files will be staged for review after the final artifacts exist. No remote is configured or contacted.

Final audit JSON, acceptance report and complete tree are recorded in docs/verification. ROS/vision/firmware implementation, dependency installation, model download, simulation, replay and physical tests remain NOT RUN. No hardware connection or actuation occurred. All authored changes are within the approved empty workspace. Stop after the Phase 00 acceptance report; Phase 01 remains unauthorized.

## 2026-11-26 — Phase 01 authorization and baseline

User approved camera-only Phase 01 foundations, tests, reporting and a verified local commit. Baseline c036e91a68b57b34471ef199940dcb4b49f2e6ae matched the supplied Phase 00 commit; main was clean. Configured Git identity now exists, resolving the historical Phase 00 commit blocker. Required architecture/hardware/test documents were read before changes.

Read-only WSL inspection initially hit sandbox service denial; authorized unsandboxed inspection succeeded. WSL 3.0.5 runs one Ubuntu 26.04.1 WSL2 distro, Python 3.14.4, Git present, /opt/ros absent. ROS/build tools were not found in that shell. User explicitly chose to defer `wsl --install --distribution Ubuntu-24.04 --no-launch` and complete Track B. No distro was installed, upgraded or removed.

## 2026-11-26 — Isolated environment and implementation

Only Windows Python 3.14.7 was registered; preferred 3.12 was unavailable. Created .venv-win with system/user site disabled. ensurepip failed on temporary-directory permissions, including a workspace-temp retry; authorized sandbox escalation recovered it. Installed compatible binary wheels only inside that venv: OpenCV 5.1.0.95 distribution, NumPy 2.5.5, PyYAML 6.0.4, pytest 9.2.0 and pinned transitive dependencies. pip check passed. System package versions were not modified.

Implemented portable image/status/configuration contracts, deterministic mock/local-video inputs, bounded camera workers/discovery/reconnects, FPS, recording/capture, keyboard/session state and OpenCV diagnostics. Default is mock; enabled motor output, network video URLs and unsafe output paths are rejected. No ROS, serial, actuator, PID, navigation, SLAM/Nav2, recognition model or learning implementation was added.

Automated mock/video tests passed before any physical camera access (initial 40, then expanded suite). Final acceptance suite: 49 passed. Improvements prompted by verification include long mock-sequence overflow handling, strict CLI source validation, safe unknown video metadata, source-failure reporting, Unicode window title and readable initial window size.

## 2026-11-26 — Camera-only physical evidence

OS inventory lists Integrated Webcam; no Logitech identity found. Source 0/DirectShow produced 180 frames at 640x480 and measured 30.0175 FPS (mean host-read 33.9690 ms). Final live GUI run produced 1,243 frames at 29.9261 FPS, correct title, Q exit and released resources. S/R/P/H controls, recording stop/start and pause/resume were observed in the earlier live run. Final mock GUI confirmed readable initial sizing and Q cleanup.

MSMF timed out at its configured open deadline, before and after disabling its hardware-transform startup option within the worker process; FAIL evidence is retained. DirectShow works and is the Windows auto default. Host receipt/read timing is not exposure latency; exposure latency is unknown. Logitech-specific, physical unplug/replug, V4L2/Linux, Python 3.12 and ROS checks remain unverified/NOT RUN.

All seven saved media artifacts decoded successfully: three PNGs and four AVI recordings, with video frame counts 60 (MOCK), 180, 24 and 996 (PHYSICAL) matching sidecars. Media remain local/ignored; checksums and reports are tracked. No other robot hardware was accessed and no actuator command was generated.

## 2026-11-26 — Errors, report and phase boundary

Recovered authoring error: one documentation patch was rejected atomically because it targeted the same README with delete/add operations; corrected it to an update. No file was deleted by that rejected patch. GUI title mojibake was corrected and visually rechecked. One UI capture arrived after the bounded first preview closed; fresh window selection was used for the next run. Existing Git core.autocrlf warnings are retained without system-setting changes.

Track B available-camera foundation is verified; complete Phase 01 acceptance remains BLOCKED by deferred Linux/ROS and actual Logitech confirmation, with MSMF FAIL explicitly retained. The Phase 01 report records actual commands, evidence, changed files/tree and remaining checks. Commit only these scoped changes with configured identity and document incomplete gates. Stop after the report/commit; do not start Phase 02.

Final staged review found extra EOF blank lines in five newly created files (Git whitespace exit 2). Removed those blank lines without behavioral changes; the staged whitespace check then returned exit 0. Final source/documentation scope checks passed; 63 files are included in the Phase 01 change, with zero raw media staged. The final automated suite remains 49 passed. Commit uses the existing verified Git identity and explicitly retains incomplete ROS/Logitech gates.

## 2026-11-29 — Phase 02 computer vision core

User approved Phase 02 after the repository was recovered and the isolated Python 3.12.10 environment was verified. Added the ROS-independent `perception_core.preprocessing` package with validated configuration, resize/normalization, BGR/RGB/GRAY/HSV conversion, Gaussian blur, Canny edges, binary/Otsu/adaptive thresholding, contour extraction, perspective transforms, explicit camera calibration/undistortion, coordinate scaling and preserved `ImageFrame` timestamp/source metadata. No device access, ROS import, model retrieval or motor path was added.

Added synthetic-image unit coverage and a deterministic sample generator. The test suite increased from 49 to 69 passing tests. Phase 02 synthetic processing benchmark: 100 640x480 frames resized to 320x240, Otsu thresholding, approximately 0.958 ms/frame and 1043 FPS on this Windows host; this is not Raspberry Pi performance evidence. Mock and recorded replay pipelines remained PASS with motor output DISABLED. Sample output manifest: `docs/verification/phase02_samples.json`; acceptance report: `docs/verification/phase02_report.md`.

Final independent review found two genuine validation edge cases and added regression coverage: non-string color spaces and malformed calibration image sizes now raise the documented exceptions. Final suite: 71 passed. Final 100-frame benchmark: approximately 0.886 ms/frame and 1129 FPS on Windows. No commit was created and Phase 03 remains stopped.

## 2026-11-29 — Phase 03 lane and road perception

Secured Phase 02 in commit `968072899cedde0fc761a4a7fbbf68cf41611f39` with annotated tag `phase-02-approved`. Implemented the software-only `perception_core.lane` package: normalized ROI masks, configurable color/Hough detection, left/right polynomial geometry, conservative obstacle candidates, structured perception results, timestamp-aware bounded tracking and debug visualization. Added synthetic unit/integration coverage and Phase 03 sample artifacts. Final full suite: 92 passed. Mock/replay pipelines remained PASS with motor output DISABLED. Phase 03 synthetic detector benchmark on Windows Python 3.12.10: 100 640x480 frames, 7.098 ms/frame mean, 140.89 FPS; this is not Raspberry Pi evidence. No hardware, ROS, Gazebo, motor command or deployment was used.
# Phase 04 — 2026-11-30

- Added ROS-independent `perception_core.lidar` models, filtering, obstacle candidates, conservative free-space/safety zones, replay/recording, optional SDK acquisition and 2D viewer.
- Added isolated optional dependencies `rplidar`, `pyserial` and matplotlib; Python 3.12.10 retained.
- Synthetic LiDAR fixture generated and complete regression suite passed (100 tests).
- COM5 opened once at 115200; RPLIDAR SDK info/health passed, but first scan attempt failed with SDK `Wrong body size`; no hardware scan result claimed and port was closed safely.
- Motor and actuator outputs remain disabled; no ROS, Pi deployment or navigation work started.
- Hardware debug found the upstream SDK's 1.0 s read timeout was too short for the first A1M8 measurement body. A configurable 2.0 s timeout (plus 0.5 s motor spin-up delay) preserved the SDK parser and yielded 3 consecutive real scans; two were complete ~360° revolutions. Real recording, replay and a 2D rendered sample passed.
# Phase 05.02 — 2026-11-30

- Added ROS-independent camera integration on top of the approved CameraSource and LaneDetector, with structured health/timing output, stale-frame rejection, diagnostics and 4 new tests.
- Physical DirectShow probe identified `Logi C270 HD WebCam` (VID_046D/PID_0825), acquired 300 frames at 1280×720 with 0 drops, produced lane geometry on 278 frames, and saved a diagnostic showing both tape boundaries. Mean end-to-end latency was 49.99 ms; one 3.74 s outlier was observed.
- Fixed a Phase 03 curvature edge case exposed by real frames. Full suite: 105 passed. No commit, tag or push performed.
- Second-stage audit isolated a 3.205 s maximum to DirectShow acquisition (processing max 42.3 ms), classified 20 near-black frames, added stale/low-information rejection, and verified 107 tests. Audit outcome: conditionally ready; controlled lighting/occlusion tests remain outstanding.
