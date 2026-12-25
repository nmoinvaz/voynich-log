"""T1808 check 2: solver_obj solves the T580 tune cipher with the domain model, and its reported objective is compared with
objective_forecast.terms. Plan: results/t1808/plan.md. No benchmark cipher and no manuscript text.

Usage (VOYNICH_ANNEAL=<solver_obj binary> VOYNICH_ORDER=5 VOYNICH_INIT_NOISE=0.001):
  t1808_solve.py REPO BIBLES WORK DL OUTDIR"""
import collections, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import objective_forecast as F  # noqa: E402
import t1800_run as T  # noqa: E402
import t1808_lm as M  # noqa: E402

R, S, L, O, H = F.R, F.S, F.L, F.O, F.H
TEXT, SEED, MOVES, RESTARTS, BAR = "t580", 0, 20_000, 4, 1e-6
lm_from = O.lm_from


def lm_with_order(text):
    """lm_from's trigram model carries no order, which terms() reads."""
    lm = lm_from(text)
    lm.order = getattr(lm, "order", 3)
    return lm


O.lm_from = lm_with_order

if __name__ == "__main__":
    od = F.setup(sys.argv[1:6])
    repo, bib, dl = H.ARGS
    S.MOVES, S.RESTARTS = MOVES, RESTARTS
    tw, truth, gwords, words, seq, tid = R.prepare(TEXT, SEED)
    of, cands = L.lattice(gwords, words, seq, tid, True)
    for spelling, fold in (("folded", True), ("literal", False)):
        text = M.domain_letters(str(dl), fold)
        R.bible_letters = lambda *a: text  # the model terms() builds
        for order in M.ORDERS:
            lm = M.model(text, order)
            for name in T.NAMES:
                got = T.run(S.RUST, T.body(TEXT, SEED, seq, lm, T.with_tail(of, cands, None, None, name)))
                per, K, choice = T.parse(got["out"], len(cands))
                want = F.terms(TEXT, SEED, K, choice)[name]
                diff = abs(got["reported"] - want)
                print(json.dumps(dict(spelling=spelling, order=order, objective=name, letters=len(lm.al), per_letter=per,
                                      reported=got["reported"], terms=want, difference=diff, passed=diff <= BAR)), flush=True)
