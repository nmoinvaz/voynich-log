import sys
from pathlib import Path
L = Path(sys.argv[1]); sys.argv = ["x", ".", str(L / "dl/bible"), str(L / "scripts"), str(L / "dl"), "/dev/null"]
sys.path.insert(0, str(L / "scripts"))
import t423_halves_solve as H
H.S.MOVES, H.S.RESTARTS = 300_000, 1
H.ARGS = (Path(".").resolve(), (L / "dl/bible").resolve(), (L / "dl").resolve()); H.O.ARGS = H.ARGS
for spec in [("control", "mdl", "Arabic", "B"), ("timm", "mdl", "Latin", "N"), ("voynich", "mdl", "Greek", "A")]:
    r = H.job(spec); print(spec, "order", r["order"], "acc", round(r.get("acc", -1), 3), "gain", round(r["gain"], 4), r["real"]["text"][:40])
