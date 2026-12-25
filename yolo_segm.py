import runpy
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PREDICT = ROOT / "yolov5" / "segment" / "predict.py"

args = sys.argv[1:]
if not args:
    args = [
        "--weights",
        "yolov5s-seg.pt",
        "--source",
        "0",
        "--device",
        "0",
        "--view-img",
        "--project",
        str(ROOT / "runs"),
        "--name",
        "segm_webcam",
        "--exist-ok",
    ]
sys.argv = [str(PREDICT), *args]
runpy.run_path(str(PREDICT), run_name="__main__")