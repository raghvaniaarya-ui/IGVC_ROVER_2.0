"""JSON scan recording and deterministic offline replay."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Iterable, Iterator
from .models import LidarScan

class ScanDatasetError(ValueError): pass

def save_scans(path: Path, scans: Iterable[LidarScan], config: dict | None = None) -> int:
    items = list(scans)
    payload = {"schema_version": 1, "sensor_model": items[0].sensor_model if items else "RPLIDAR A1M8",
               "configuration": config or {}, "scans": [s.to_dict() for s in items]}
    path.parent.mkdir(parents=True, exist_ok=True); path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return len(items)

def load_scans(path: Path) -> list[LidarScan]:
    try: payload=json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc: raise ScanDatasetError(str(exc)) from exc
    if payload.get("schema_version") != 1 or not isinstance(payload.get("scans"), list): raise ScanDatasetError("invalid scan dataset")
    scans=[]
    from .models import LidarMeasurement
    for item in payload["scans"]:
        measurements=[LidarMeasurement(**m) for m in item.get("measurements", [])]
        scans.append(LidarScan(item["scan_id"], item["timestamp"], item.get("source_id","recorded"),
                               item.get("sensor_model",payload.get("sensor_model","unknown")), measurements,
                               item.get("complete",True), measurements.copy()))
    return scans

def replay_scans(path: Path) -> Iterator[LidarScan]:
    yield from load_scans(path)
