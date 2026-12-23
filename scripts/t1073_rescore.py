"""T1073: name the traits missed by the replayed A seed 456 text at k .5. Usage: t1073_rescore.py REPO BIBLES WORK DL"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t513_core_chart as C  # noqa: E402

C.mx.setup(sys.argv[1], sys.argv[4])
W = C.W
for L in "AB":
    W.V[L] = C.SC.structure(L); W.TV[L] = C.T4.measures(W.V[L], C.T4.SEED); W.TAB[L] = C.TW.table(C.SC.words(W.V[L]))
W.LINK["A"] = C.U.unfitted(W.TAB["A"], C.CHART)
named = C.F.core_chart(W.TAB); _, bare = C.bare_chart(W.TAB)
for dest, chart in ((C.PREFIXED, named), (C.BARE, bare)):
    dest[id(W.TAB["A"])] = {e: W.TAB["A"][1].index(c) for e, c in chart.items() if c in W.TAB["A"][1]}
x = C.run(("A", .5, 456, True))
saved = (Path(__file__).resolve().parent.parent / "results/t513/k050_A_seed456.lines.jsonl").read_text()
print("text identical to results/t513:", C.U.dumps(x["T"]) == saved)
print("misses:", ", ".join(x["miss"]))
