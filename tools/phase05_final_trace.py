"""Raw per-frame physical trace for Phase 05.02 accounting."""
from __future__ import annotations
import json,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from perception_core.camera.config import CameraConfig
from perception_core.camera.pipeline import CameraPerceptionPipeline

def main():
    outdir=Path('data/captures/phase05_final'); outdir.mkdir(parents=True,exist_ok=True)
    pipe=CameraPerceptionPipeline(CameraConfig(source=0,backend='dshow',width=1280,height=720,fps=30)); rows=[]; started=time.perf_counter()
    try:
        for index in range(300):
            out=pipe.read(); lane=out.lane; frame=pipe.last_frame
            rows.append({'index':index,'sequence':out.sequence,'camera_valid':out.camera_valid,'stale':out.stale,'reason':out.reason,
                         'health':out.health.status.value,'acquisition_ms':out.acquisition_ms,'processing_ms':out.processing_ms,'total_ms':out.total_ms,
                         'confidence':lane.confidence if lane else 0.0,'left':bool(lane and lane.left_boundary),'right':bool(lane and lane.right_boundary),
                         'receipt_monotonic_ns':frame.receipt_monotonic_ns if frame else None})
    finally: pipe.close()
    path=outdir/'frame_trace.json'; path.write_text(json.dumps({'frames':rows,'elapsed_s':time.perf_counter()-started},indent=2),encoding='utf-8')
    from collections import Counter
    print(json.dumps({'trace':str(path),'rows':len(rows),'indices':sorted(set(range(300))-set(r['index'] for r in rows)),
        'sequence_values':[r['sequence'] for r in rows if r['sequence'] is None],
        'counts':dict(Counter(('stale' if r['stale'] else r['reason'] if r['reason'] else 'lane' if r['confidence']>0 else 'no_lane') for r in rows))},indent=2),flush=True)
if __name__=='__main__': main()
