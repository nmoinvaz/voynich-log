"""Time one T562 control text (seed 680, p_h 0, B). Prints only times.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t1201_time.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
t0 = time.time()
import t562_inner_lift_dose as D  # noqa: E402


def lap(name):
    global t0
    print(f"{name} {time.time() - t0:.1f} s", flush=True)
    t0 = time.time()


E, T, C, K, M, N, U, R, SC, SLOT, W, J = D.E, D.T, D.C, D.K, D.M, D.N, D.U, D.R, D.SC, D.SLOT, D.W, D.J
C.setup()
words = SC.words(SC.structure("B"))
total, last = E.collections.Counter(g for w in words for g in w), E.collections.Counter(w[-1] for w in words)
D.setup(sorted(g for g in total if 2 * last[g] >= total[g]), {})
for L in "AB":
    T.VOY[L] = {"words": SC.words(SC.structure(L))}
    slot, m = SLOT.score(T.VOY[L]["words"]), R.measure(U.V[L])
    T.VOY[L].update(t448=m["t448"], near=m["near"], split=C.joins(SC.words(U.V[L]))[1], gates=C.D9.gate_measures(N.flat(U.V[L])),
                    tok_R=slot["tok_R"], typ_R=slot["typ_R"], t529=J.ratio_of(SC.words(SC.structure(L))),
                    join=W.regular_join(SC.structure(L)))
lap("setup")
X, truth = D.make(("B", 0.0, 680)); lap("generate")
D.read(X, truth, "B", 680); lap("read")
E.score(((None, None, "B"), X)); lap("score")
