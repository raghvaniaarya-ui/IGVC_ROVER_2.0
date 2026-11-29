"""Generate deterministic Phase 02 synthetic sample images and a manifest."""

from hashlib import sha256
import json
from pathlib import Path
import sys

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from perception_core.preprocessing import ImagePreprocessor, PreprocessingConfig


def main() -> int:
    root = ROOT
    output_dir = root / "data" / "captures" / "phase02"
    output_dir.mkdir(parents=True, exist_ok=True)
    height, width = 240, 320
    source = np.zeros((height, width, 3), dtype=np.uint8)
    source[:] = (35, 55, 75)
    cv2.rectangle(source, (15, 15), (width - 16, height - 16), (90, 130, 170), 2)
    cv2.line(source, (width // 2 - 55, height - 1), (width // 2 - 15, 70), (255, 255, 255), 5)
    cv2.line(source, (width // 2 + 55, height - 1), (width // 2 + 15, 70), (255, 255, 255), 5)
    cv2.circle(source, (width // 2, 115), 22, (0, 0, 255), -1)
    cv2.putText(source, "AegisDrive", (22, 48), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 220, 255), 2, cv2.LINE_AA)

    config = PreprocessingConfig(resize=(160, 120), normalize=True, blur_kernel=(5, 5),
                                 canny_low=40, canny_high=120, threshold_mode="otsu")
    result = ImagePreprocessor(config).process(source)
    outputs = {
        "input_bgr": source,
        "processed": result.image,
        "gray": result.gray,
        "edges": result.edges,
        "threshold": result.threshold,
    }
    manifest = {"schema_version": 1, "phase": "02", "evidence_class": "MOCK",
                "motor_output": "DISABLED", "config": config.__dict__, "outputs": []}
    for name, image in outputs.items():
        if image is None:
            continue
        path = output_dir / f"{name}.png"
        if not cv2.imwrite(str(path), image):
            raise OSError(f"failed to write {path}")
        manifest["outputs"].append({"name": name, "path": str(path.relative_to(root)),
                                    "shape": list(image.shape), "sha256": sha256(path.read_bytes()).hexdigest()})
    report = root / "docs" / "verification" / "phase02_samples.json"
    report.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
