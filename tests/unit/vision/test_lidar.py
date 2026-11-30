from pathlib import Path
import json
import math
import pytest
from perception_core.lidar.models import LidarMeasurement, LidarScan, normalize_angle
from perception_core.lidar.config import LidarConfig, LidarConfigurationError, SafetyZoneConfig
from perception_core.lidar.processing import validate_measurement, filter_scan, scan_to_points
from perception_core.lidar.filtering import median_filter, reject_outliers
from perception_core.lidar.obstacle_detection import detect_obstacles
from perception_core.lidar.free_space import estimate_free_space, monitor_safety_zones
from perception_core.lidar.recording import save_scans, load_scans, replay_scans

def m(angle, distance, valid=True): return LidarMeasurement(angle, distance, 10, valid)

def test_angle_normalization_and_cartesian():
    assert normalize_angle(-10) == 350
    p=m(90,1000).to_cartesian(); assert p.x_mm == pytest.approx(0); assert p.y_mm == pytest.approx(1000)

def test_validation_and_raw_preservation():
    cfg=LidarConfig(); scan=LidarScan.now(1,[m(0,0),m(90,1000),m(180,20000)])
    filtered=filter_scan(scan,cfg); assert len(filtered.measurements)==1; assert len(filtered.raw_measurements)==3
    assert validate_measurement(m(0,1000),cfg); assert not validate_measurement(m(0,0),cfg)

def test_filtering_and_points():
    values=[m(0,1000),m(1,1020),m(2,980)]
    assert median_filter(values)[1].distance_mm == pytest.approx(1000)
    assert not reject_outliers([m(0,100),m(1,1000)],200)[1].valid
    assert len(scan_to_points(LidarScan.now(1,values)))==3

def test_obstacle_clustering_front():
    candidates=detect_obstacles([m(a,1000) for a in (0,2,4)] + [m(90,4000)])
    assert len(candidates)==1; assert candidates[0].sector=="front"; assert candidates[0].confidence>0

def test_free_space_is_conservative():
    result=estimate_free_space([m(0,500),m(1,500),m(90,3000)])
    front=next(x for x in result if x.name=="front"); assert front.blocked
    rear=next(x for x in result if x.name=="rear"); assert rear.insufficient_data; assert rear.confidence==0

def test_safety_zone_states():
    zone=SafetyZoneConfig("front",350,10,1000,500)
    assert monitor_safety_zones([m(0,400)],[zone])[0].state=="critical"
    assert monitor_safety_zones([],[zone])[0].state=="unknown"

def test_recording_roundtrip(tmp_path: Path):
    path=tmp_path/"scan.json"; scan=LidarScan.now(1,[m(0,1000)])
    assert save_scans(path,[scan],{"port":"COM5"})==1
    loaded=load_scans(path); assert loaded[0].scan_id==1; assert len(list(replay_scans(path)))==1

def test_config_validation():
    assert LidarConfig.from_mapping({"port":"COM7"}).port=="COM7"
    with pytest.raises(LidarConfigurationError): LidarConfig(min_range_mm=1000,max_range_mm=10)
