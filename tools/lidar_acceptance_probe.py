"""Bounded real-sensor acceptance probe; records three consecutive scans."""
import sys, time, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from perception_core.lidar.acquisition import RplidarAcquisition
from perception_core.lidar.config import LidarConfig
from perception_core.lidar.recording import save_scans, load_scans
from perception_core.lidar.processing import filter_scan
from perception_core.lidar.obstacle_detection import detect_obstacles
from perception_core.lidar.free_space import estimate_free_space

root=Path(__file__).resolve().parents[1]; out=root/"data"/"captures"/"phase04"; out.mkdir(parents=True,exist_ok=True)
cfg=LidarConfig(port="COM5", serial_timeout_s=2.0, motor_start_delay_s=0.5)
acq=RplidarAcquisition(cfg); scans=[]; started=time.perf_counter()
try:
    acq.connect()
    for scan in acq.scans():
        scans.append(scan)
        if len(scans)>=3: break
    path=out/"rplidar_com5.json"; save_scans(path,scans,{"port":"COM5","baudrate":115200,"motor_output_enabled":False})
    filtered=[filter_scan(s,cfg) for s in scans]
    candidates=[detect_obstacles(s.measurements,cfg) for s in filtered]
    free=[estimate_free_space(s.measurements,cfg) for s in filtered]
    loaded=load_scans(path)
    print(json.dumps({"status":"PASS","scan_count":len(scans),"measurement_counts":[len(s.measurements) for s in scans],
                      "valid_measurement_counts":[len(s.valid_measurements()) for s in filtered],
                      "obstacle_candidate_counts":[len(x) for x in candidates],
                      "free_space_sector_counts":[len(x) for x in free],"replay_scan_count":len(loaded),
                      "elapsed_s":time.perf_counter()-started,"path":str(path)},indent=2),flush=True)
except Exception as exc:
    print(json.dumps({"status":"FAIL","error":f"{type(exc).__name__}: {exc}","scans_received":len(scans)}),flush=True)
finally:
    acq.stop()
