"""T1124: write the Naibbe and Timm panel texts as .lines.jsonl for t460_h2.py score.
Usage: t1124_inputs.py REPO BIBLES WORK DL OUTDIR"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t456_gates as T  # noqa: E402

mx.setup(sys.argv[1], sys.argv[4])
out = Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
P = T.panel(Path(sys.argv[4]))
for name, key in (("naibbe", "Naibbe"), ("timm", "Timm")):
    with open(out / f"{name}.lines.jsonl", "w") as f:
        for ln in P[key]: f.write(json.dumps(["".join(w) for w in ln]) + "\n")
