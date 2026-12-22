"""T718 exploratory: item 1 half plant at the q of the last (failed) calibration check, hands in language B. Not a gate under the rule.
Usage: t718_xgate.py REPO BIBLES SCRIPTS DL OUTDIR READING CELL     CELL: 2 | 3.  Writes gate_READING_CELL_x1.json."""
import json, sys, time
from pathlib import Path
ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t718_gate as G  # noqa: E402
C = G.C
sys.argv = ARGS
if __name__ == "__main__":
    repo, out = ARGS[1], Path(ARGS[5]); reading, cell = ARGS[6:8]; hand, lang = G.CELL[cell]
    C.P.setup(ARGS[1], ARGS[2], ARGS[4])
    cal = json.loads((out / f"calib_{reading}_1_{lang}.json").read_text()); q = cal["q"]; t0 = time.time()
    B = C.load(repo, reading); base, plant, nadj = G.evaluators(B, hand, lang, "1", q)
    g0 = json.loads((out / f"gate_{reading}_{cell}_1.json").read_text()); bar = g0["bar"]
    pl = [plant(G.PBASE + i, G.PSEED + i) for i in range(G.NRUN)]
    det = sum(v > bar for v in pl)
    (out / f"gate_{reading}_{cell}_x1.json").write_text(json.dumps(dict(reading=reading, cell=cell, q=q, bar=bar, planted=pl, detected=det, exploratory=True, calibrated=cal["ok"]), indent=1))
    print(reading, cell, "x1 q", round(q, 4), "bar", round(bar, 3), "detected", det, f"{time.time() - t0:.0f}s", flush=True)
