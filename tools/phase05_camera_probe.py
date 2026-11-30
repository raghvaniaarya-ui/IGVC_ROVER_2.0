"""Bounded physical Logitech camera probe; no motors or actuators."""
from __future__ import annotations
import json, sys, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from perception_core.camera.config import CameraConfig
from perception_core.camera.pipeline import CameraPerceptionPipeline
from perception_core.camera.diagnostics import PerformanceWindow, render_diagnostic

def main():
    cfg=CameraConfig(source=0,backend="dshow",width=1280,height=720,fps=30)
    pipe=CameraPerceptionPipeline(cfg); perf=PerformanceWindow(); frames=[]; detections=0; drops=0; started=time.perf_counter(); image=None; last=None
    try:
        for _ in range(300):
            out=pipe.read(); perf.add(out.total_ms); last=out
            if out.camera_valid:
                frames.append(out.sequence)
                if out.lane and out.lane.confidence > 0:
                    detections += 1
                if out.lane and out.lane.confidence > 0 and image is None and pipe.last_frame is not None:
                    image=render_diagnostic(pipe.last_frame.image,out)
            else: drops += 1
        elapsed=time.perf_counter()-started
        if image is not None:
            import cv2
            cv2.imwrite("data/captures/phase05_camera_diagnostic.png",image)
        print(json.dumps({"evidence_class":"PHYSICAL","camera":"Logi C270 HD WebCam (VID_046D/PID_0825)","backend":"dshow","frames":len(frames),"lane_detections":detections,"drops":drops,"elapsed_s":elapsed,"delivery_fps":len(frames)/elapsed,"last_output":last.to_dict() if last else None,"performance":perf.summary(),"diagnostic":"data/captures/phase05_camera_diagnostic.png" if image is not None else None,"motor_output":"DISABLED"},indent=2),flush=True)
    finally: pipe.close()

if __name__ == "__main__": main()
