"""Non-blocking diagnostic image composition and performance counters."""
from __future__ import annotations
from dataclasses import dataclass, field
import time
import cv2
import numpy as np
from ..lane.visualization import render_debug
from .models import CameraPerceptionOutput

@dataclass
class PerformanceWindow:
    samples: list[float] = field(default_factory=list)
    drops: int = 0
    def add(self, duration_ms: float): self.samples.append(float(duration_ms))
    def summary(self) -> dict:
        if not self.samples: return {"frames":0,"drops":self.drops}
        a=np.asarray(self.samples); return {"frames":len(a),"drops":self.drops,"mean_ms":float(a.mean()),"p50_ms":float(np.percentile(a,50)),"p95_ms":float(np.percentile(a,95)),"p99_ms":float(np.percentile(a,99)),"min_ms":float(a.min()),"max_ms":float(a.max()),"fps":float(1000/a.mean())}

def render_diagnostic(image: np.ndarray, output: CameraPerceptionOutput) -> np.ndarray:
    if output.lane is not None: image=render_debug(image,output.lane)
    else: image=image.copy()
    lane=output.lane; text=f"health={output.health.status.value} fps={1000/output.total_ms:.1f} latency={output.total_ms:.1f}ms conf={lane.confidence:.2f}" if output.total_ms>0 else "invalid camera frame"
    cv2.putText(image,text,(12,28),cv2.FONT_HERSHEY_SIMPLEX,.65,(0,255,255),2,cv2.LINE_AA)
    if lane and lane.lane_center_x is not None:
        cv2.line(image,(int(image.shape[1]/2),image.shape[0]-1),(int(lane.lane_center_x),image.shape[0]-1),(255,0,255),3)
    return image
