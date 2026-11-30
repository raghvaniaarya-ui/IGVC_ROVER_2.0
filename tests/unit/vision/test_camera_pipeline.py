import numpy as np
import pytest
import time
from perception_core.camera.config import CameraConfig, CameraConfigurationError
from perception_core.camera.diagnostics import PerformanceWindow, render_diagnostic
from perception_core.camera.pipeline import CameraPerceptionPipeline
from perception_core.contracts import ReadResult, Status, ImageFrame

def test_camera_config_validation():
    assert CameraConfig(width=1280,height=720).camera_source == 0
    with pytest.raises(CameraConfigurationError): CameraConfig(width=1)

def test_performance_percentiles():
    p=PerformanceWindow(); [p.add(v) for v in (10,20,30)]
    assert p.summary()["frames"]==3 and p.summary()["p95_ms"] >= 20

def test_pipeline_with_injected_source_and_lane():
    class Source:
        attempts=1
        def __init__(self,*_): self.done=False
        def read(self):
            image=np.zeros((100,160,3),dtype=np.uint8); image[:,20:25]=255; image[:,135:140]=255
            f=ImageFrame(image,1,"camera:test","TEST",1,"HOST",time.monotonic_ns(),1.0)
            return ReadResult(Status.CONNECTED,f)
        def close(self): pass
    p=CameraPerceptionPipeline(CameraConfig(width=160,height=100),source_factory=Source)
    out=p.read(); assert out.camera_valid and out.sequence==1 and out.health.status.value=="CONNECTED"; p.close()

def test_pipeline_handles_disconnect():
    class Source:
        attempts=2
        def __init__(self,*_): pass
        def read(self): return ReadResult(Status.EXHAUSTED,reason="gone")
        def close(self): pass
    out=CameraPerceptionPipeline(CameraConfig(),source_factory=Source).read()
    assert not out.camera_valid and out.health.status.value=="DISCONNECTED"


def test_pipeline_rejects_excessive_acquisition_latency():
    class Source:
        attempts=1
        def __init__(self,*_): pass
        def read(self):
            image=np.zeros((20,20,3),dtype=np.uint8)
            f=ImageFrame(image,1,"camera:test","TEST",1,"HOST",time.monotonic_ns(),2000.0)
            return ReadResult(Status.CONNECTED,f)
        def close(self): pass
    out=CameraPerceptionPipeline(CameraConfig(stale_after_s=0.5),source_factory=Source).read()
    assert out.stale and out.reason == "acquisition exceeded stale limit"


def test_pipeline_rejects_low_information_frame():
    class Source:
        attempts=1
        def __init__(self,*_): pass
        def read(self):
            f=ImageFrame(np.full((20,20,3),2,dtype=np.uint8),1,"camera:test","TEST",1,"HOST",time.monotonic_ns(),1.0)
            return ReadResult(Status.CONNECTED,f)
        def close(self): pass
    out=CameraPerceptionPipeline(CameraConfig(),source_factory=Source).read()
    assert not out.camera_valid and out.reason == "low-information frame"
