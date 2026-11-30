"""Second-stage bounded physical audit probe with stage-level timings."""
from __future__ import annotations
import json, sys, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from perception_core.camera.config import CameraConfig
from perception_core.camera.pipeline import CameraPerceptionPipeline
import cv2

def pct(xs,p):
    if not xs:return None
    import numpy as np
    return float(np.percentile(np.asarray(xs),p))

def main():
    pipe=CameraPerceptionPipeline(CameraConfig(source=0,backend="dshow",width=1280,height=720,fps=30)); outputs=[]; receipt_gaps=[]; started=time.perf_counter_ns(); previous=None; failed_saved=0
    evidence=Path("data/captures/phase05_audit_failures"); evidence.mkdir(parents=True,exist_ok=True)
    try:
        for _ in range(300):
            out=pipe.read(); outputs.append(out)
            if out.lane is not None and out.lane.confidence <= 0 and pipe.last_frame is not None and failed_saved < 5:
                cv2.imwrite(str(evidence/f"failure_{failed_saved+1:02d}.png"),pipe.last_frame.image); failed_saved += 1
            if pipe.last_frame is not None:
                now=pipe.last_frame.receipt_monotonic_ns
                if previous is not None: receipt_gaps.append((now-previous)/1e6)
                previous=now
    finally: pipe.close()
    valid=[o for o in outputs if o.camera_valid]; detected=[o for o in valid if o.lane is not None and o.lane.confidence>0]
    acq=[o.acquisition_ms for o in outputs]; proc=[o.processing_ms for o in outputs]; total=[o.total_ms for o in outputs]
    failures={}; lane_classes={"both":0,"left_only":0,"right_only":0,"none":0,"stale":0}
    for o in outputs:
        if o.reason or not o.camera_valid: failures[o.reason or "no_lane_output"]=failures.get(o.reason or "no_lane_output",0)+1
        if o.stale: lane_classes["stale"] += 1
        elif o.lane is None or o.lane.confidence <= 0:
            lane_classes["none"] += 1
        elif o.lane.left_boundary is not None and o.lane.right_boundary is not None: lane_classes["both"] += 1
        elif o.lane.left_boundary is not None: lane_classes["left_only"] += 1
        else: lane_classes["right_only"] += 1
    print(json.dumps({"frames":len(outputs),"camera_valid":len(valid),"lane_detected":len(detected),"failures":failures,"lane_classes":lane_classes,
        "acquisition":{"mean":sum(acq)/len(acq),"p95":pct(acq,95),"p99":pct(acq,99),"max":max(acq)},
        "processing":{"mean":sum(proc)/len(proc),"p95":pct(proc,95),"p99":pct(proc,99),"max":max(proc)},
        "total":{"mean":sum(total)/len(total),"p95":pct(total,95),"p99":pct(total,99),"max":max(total)},
        "receipt_gap_ms":{"mean":sum(receipt_gaps)/len(receipt_gaps),"p95":pct(receipt_gaps,95),"max":max(receipt_gaps)},
        "wall_s":(time.perf_counter_ns()-started)/1e9},indent=2),flush=True)

if __name__=="__main__":main()
