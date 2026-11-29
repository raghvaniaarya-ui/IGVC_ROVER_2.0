"""Generate deterministic Phase 03 lane/road perception sample outputs."""

from hashlib import sha256
import json
from pathlib import Path
import sys

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from perception_core.contracts import ImageFrame
from perception_core.lane import LaneDetector, render_debug


def main() -> int:
    output_dir = ROOT / "data" / "captures" / "phase03"
    output_dir.mkdir(parents=True, exist_ok=True)
    height, width = 480, 640
    image = np.zeros((height, width, 3), np.uint8)
    image[:] = (42, 42, 42)
    cv2.line(image, (120, 479), (270, 250), (255, 255, 255), 8)
    cv2.line(image, (520, 479), (370, 250), (255, 255, 255), 8)
    cv2.rectangle(image, (285, 330), (350, 390), (255, 255, 255), -1)
    cv2.putText(image, "Phase 03", (22, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 220, 255), 2, cv2.LINE_AA)
    frame = ImageFrame(image, 1, "mock:phase03", "MOCK", 123, "SYNTHETIC", 456, 0.1)
    result = LaneDetector().detect(frame)
    debug = render_debug(image, result)
    outputs = {"input": image, "roi_mask": result.roi_mask, "lane_mask": result.lane_mask, "debug": debug}
    manifest = {"schema_version": 1, "phase": "03", "evidence_class": "MOCK",
                "motor_output": "DISABLED", "result": {"valid": result.valid,
                "confidence": result.confidence, "lane_center_x": result.lane_center_x,
                "lane_width_pixels": result.lane_width_pixels, "tracking_status": result.tracking_status.value,
                "obstacle_candidates": len(result.obstacle_candidates)}, "outputs": []}
    for name, array in outputs.items():
        if array is None:
            continue
        if array.ndim == 2:
            array = cv2.cvtColor(array, cv2.COLOR_GRAY2BGR)
        path = output_dir / f"{name}.png"
        if not cv2.imwrite(str(path), array):
            raise OSError(f"failed to write {path}")
        manifest["outputs"].append({"name": name, "path": str(path.relative_to(ROOT)),
                                    "shape": list(array.shape), "sha256": sha256(path.read_bytes()).hexdigest()})
    report = ROOT / "docs" / "verification" / "phase03_samples.json"
    report.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
