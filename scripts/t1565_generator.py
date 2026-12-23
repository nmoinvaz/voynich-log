"""Generator control: T581's committed generator, unchanged, on B seed 910. Run after the counts are committed.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t1565_generator.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t581_runon_less_lift as T81  # noqa: E402

assert os.environ.get("PYTHONHASHSEED") == "0"
out = Path(sys.argv[5]).resolve()
(out / "grid").mkdir(parents=True, exist_ok=True)
T81.R.setup(out)
res = HERE.parent / "results"
was = json.loads((res / "t581/verdict.json").read_text())["x050_h025_B_seed910"]["recovered"]
_, x = T81.R.control((.5, .025, 910, str(res / "t581/B_seed910"), was))
print(json.dumps({"lines_identical": x["identical"][0], "layout_identical": x["identical"][1], "reader": x["recovered"],
                  "recorded": was, "shared": x["shared"], "edges_changed": x["edges_changed"], "over_cap": x["over_cap"]}, indent=1))
