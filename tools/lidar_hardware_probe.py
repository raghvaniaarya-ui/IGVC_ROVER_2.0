"""One-shot, bounded RPLIDAR hardware probe; never enables motor output."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from perception_core.lidar.acquisition import RplidarAcquisition
from perception_core.lidar.config import LidarConfig
import traceback

acq = RplidarAcquisition(LidarConfig(port="COM5"))
try:
    acq.connect(); print("SDK_CONNECT=PASS", flush=True)
    print("INFO=", acq._lidar.get_info(), flush=True)
    print("HEALTH=", acq._lidar.get_health(), flush=True)
    scan = next(acq.scans()); print("SCAN=PASS", scan.scan_id, len(scan.measurements), flush=True)
except Exception as exc:
    print(type(exc).__name__, str(exc), flush=True); traceback.print_exc()
finally:
    acq.stop(); print("SDK_CLOSED=TRUE", flush=True)
