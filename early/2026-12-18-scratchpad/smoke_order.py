import sys, time
from pathlib import Path
L = Path(sys.argv[1]); MV, RS = sys.argv[2], sys.argv[3]; sys.argv = ["x", ".", str(L / "dl/bible"), str(L / "scripts"), str(L / "dl"), "/dev/null"]
sys.path.insert(0, str(L / "scripts"))
import t423_halves_solve as H
H.S.MOVES, H.S.RESTARTS = int(MV), int(RS)
H.ARGS = (Path(".").resolve(), (L / "dl/bible").resolve(), (L / "dl").resolve()); H.O.ARGS = H.ARGS
t = time.time(); r = H.naibbe_job(("mdl", 0))
print(H.S.ORDER, round(r["acc"], 3), round(r["split_match"], 3), r["types"], f"{time.time() - t:.0f}s", r["text"][:50])
