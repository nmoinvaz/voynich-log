"""T1073: time the setup and one T513 walk per section, printing times only. Usage: t1073_time.py REPO BIBLES WORK DL"""
import sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
t0 = time.time(); p0 = time.process_time()
import t513_core_chart as C  # noqa: E402

C.mx.setup(sys.argv[1], sys.argv[4])
W = C.W
for L in "AB":
    W.V[L] = C.SC.structure(L); W.TV[L] = C.T4.measures(W.V[L], C.T4.SEED); W.TAB[L] = C.TW.table(C.SC.words(W.V[L]))
rows_a, shown = C.U.unfitted(W.TAB["A"], C.CHART)
on_b = {g: [r for r, p in enumerate(W.TAB["B"][0]) if (p[0] if p else "empty") == h] for g, (h, _) in shown.items()}
W.LINK["A"] = rows_a, shown
W.LINK["B"] = {g: r for g, r in on_b.items() if r}, None
named = C.F.core_chart(W.TAB); _, bare = C.bare_chart(W.TAB)
for L in "AB":
    for dest, chart in ((C.PREFIXED, named), (C.BARE, bare)):
        dest[id(W.TAB[L])] = {e: W.TAB[L][1].index(c) for e, c in chart.items() if c in W.TAB[L][1]}
print(f"setup wall {time.time() - t0:.1f}s cpu {time.process_time() - p0:.1f}s", flush=True)
for L in "AB":
    t, p = time.time(), time.process_time()
    C.run((L, .5, C.SEEDS[L][0], True))
    print(f"one walk {L} wall {time.time() - t:.1f}s cpu {time.process_time() - p:.1f}s", flush=True)
