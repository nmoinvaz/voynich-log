"""Power forecast for the junction-keeping surrogate check of F1871, on planted German only (no Voynich solve).
Usage: python3.14 -B -s scripts/surrogate_junction_forecast.py"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import surrogate_junction as S  # noqa: E402
import t1784_lib as L  # noqa: E402
import t1786_lib as B  # noqa: E402

T = S.T


def main():
    S.self_test()
    solver, p = L.Solver(), B.params()
    model = L.Model("German", solver.tmp.name)
    layout = T.take(S.raw("B"), T.NSTRETCH)
    assert T.ntok(layout) == T.NSTRETCH == len(model.stretch["dev"])
    spelled, fams, _ = S.plant_raw(model.stretch["dev"], layout, T.chain(), "1791-forecast-German-1")
    null = S.swap(spelled, 0)
    S.check(spelled, null)
    texts = {"planted": fams, **{f"planted J{k}": S.merged(S.swap(spelled, k)) for k in (1, 2, 3)},
             "null J0": S.merged(null), **{f"null J0 J{k}": S.merged(S.swap(null, k)) for k in (1, 2, 3)}}
    jobs = {name: L.Text(solver, model, l, p) for name, l in texts.items()}
    out = {}
    for name, j in jobs.items():
        r = j.report()
        out[name] = {k: r[k] for k in ("H", "spread", "H_restarts", "keyed")}
        print(f"{name}: H {r['H']:+.4f} spread {r['spread']:.4f} keyed {r['keyed']:.0%}", flush=True)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
