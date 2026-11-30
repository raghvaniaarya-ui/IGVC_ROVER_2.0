"""Automated 300-frame physical condition measurement."""
from __future__ import annotations
import argparse,json,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from perception_core.camera.config import CameraConfig
from perception_core.camera.pipeline import CameraPerceptionPipeline

def pct(v,p): return float(np.percentile(np.asarray(v),p)) if v else None
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('condition'); args=ap.parse_args()
    root=Path('data/captures/phase05_conditions')/args.condition; root.mkdir(parents=True,exist_ok=True)
    pipe=CameraPerceptionPipeline(CameraConfig(source=0,backend='dshow',width=1280,height=720,fps=30)); rows=[]; start=time.perf_counter()
    try:
        for i in range(300):
            o=pipe.read(); lane=o.lane
            rows.append({'index':i,'sequence':o.sequence,'valid':o.camera_valid,'stale':o.stale,'reason':o.reason,'confidence':lane.confidence if lane else 0.0,'both':bool(lane and lane.left_boundary and lane.right_boundary),'acq_ms':o.acquisition_ms,'processing_ms':o.processing_ms,'total_ms':o.total_ms})
    finally: pipe.close()
    total=[x['total_ms'] for x in rows]; acq=[x['acq_ms'] for x in rows]; proc=[x['processing_ms'] for x in rows]; success=[x for x in rows if x['both'] and x['confidence']>0]
    report={'condition':args.condition,'frames':len(rows),'camera_valid':sum(x['valid'] for x in rows),'lane_success':len(success),'lane_failure':len(rows)-len(success),'false_positive_measurement':'NOT DETERMINABLE WITHOUT NEGATIVE SCENE GROUND TRUTH','confidence_mean':float(np.mean([x['confidence'] for x in success])) if success else 0.0,'confidence_p05':pct([x['confidence'] for x in success],5),'latency_ms':{'mean':float(np.mean(total)),'p95':pct(total,95),'p99':pct(total,99),'max':max(total),'acquisition_max':max(acq),'processing_max':max(proc)},'failure_reasons':{},'elapsed_s':time.perf_counter()-start,'motor_output':'DISABLED'}
    for x in rows:
        if not x['both']: report['failure_reasons'][x['reason'] or 'no_lane_geometry']=report['failure_reasons'].get(x['reason'] or 'no_lane_geometry',0)+1
    (root/'frame_trace.json').write_text(json.dumps(rows,indent=2),encoding='utf-8'); (root/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8'); print(json.dumps(report,indent=2),flush=True)
if __name__=='__main__': main()
