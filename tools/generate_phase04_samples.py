"""Generate a deterministic synthetic scan fixture and manifest."""
from pathlib import Path
import hashlib, json, sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from perception_core.lidar.models import LidarMeasurement, LidarScan
from perception_core.lidar.recording import save_scans

root=Path(__file__).resolve().parents[1]; out=root/"data"/"captures"/"phase04"; out.mkdir(parents=True,exist_ok=True)
measurements=[]
for angle in range(360):
    distance=4000.0
    if angle in range(358,360) or angle in range(0,3): distance=850.0
    if angle in range(88,94): distance=1500.0
    measurements.append(LidarMeasurement(angle,distance,20,True))
path=out/"synthetic_scan.json"; save_scans(path,[LidarScan(1,1700000000.0,source_id="synthetic",measurements=measurements)],{"port":"none","motor_output_enabled":False})
manifest={"evidence":"MOCK","path":str(path.relative_to(root)).replace('\\','/'),"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"scan_count":1,"measurement_count":360}
(root/"docs"/"verification"/"phase04_samples.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
