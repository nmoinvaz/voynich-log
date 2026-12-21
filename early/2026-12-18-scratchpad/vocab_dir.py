import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / "Source/voynich-log/scripts"))
import mx  # noqa
from t289_fuse import fabriquer, BEST
mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
import fabriquer as F1; LOCAL = F1.retoucher; import fabriquer2 as F2, fabriquer3 as F3
F1.retoucher = LOCAL; sys.argv = argv; F3.B.N_MEL = 8; INT = json.loads((fab / "INTERVALLES2.json").read_text())["B"]
mep, res, VOC = F2.section("B", BEST["reserve"]); p = fabriquer(F1, mep, res, BEST, 21, 0.8, 60)
m = F3.B.mesurer(p); fl = [w for pg in p for l in pg for w in l]
m["mots_existants"] = round(sum(w in VOC for w in fl) / len(fl), 4); m["formes_existantes"] = round(sum(w in VOC for w in set(fl)) / len(set(fl)), 4)
v = F3.B.mesurer(F3.B.voynich("ZL", "B"))
print("| Measure | Target range | Voynich B | Scribe (T287, seed 21) | Direction |\n|---|---|---:|---:|---|")
for k, (lo, hi) in INT.items():
    x = m[k]; d = "low" if x < lo else "high" if x > hi else "ok"
    print(f"| {k} | {lo:.3f} to {hi:.3f} | {v.get(k, float('nan')):.3f} | {x:.3f} | {d} |")
