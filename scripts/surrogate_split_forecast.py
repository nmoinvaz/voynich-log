"""Power forecast for splitting T1791's surrogate into edge-only and position-only swaps, on texts with no Voynich
solve: a junction-only text, a position-only text and planted German.
Usage: python3.14 -B -s scripts/surrogate_split_forecast.py"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import surrogate_junction as S  # noqa: E402
import t1784_lib as L  # noqa: E402
import t1786_lib as B  # noqa: E402

T, KS = S.T, (1, 2, 3)


def reading(x, je, jp):
    beats = lambda js: all(x["H"] - j["H"] > max(x["spread"], j["spread"]) for j in js)
    keeps = lambda js: x["H"] <= max(j["H"] for j in js)
    if keeps(je) and beats(jp): return "edge"
    if keeps(jp) and beats(je): return "place"
    return "neither or both"


def main():
    S.self_test()
    solver, p = L.Solver(), B.params()
    model = L.Model("German", solver.tmp.name)
    v = S.raw("B")
    layout = T.take(v, T.NSTRETCH)
    planted, _, _ = S.plant_raw(model.stretch["dev"], layout, T.chain(), "1793-forecast-German-1")
    controls = {"junction text": S.junction_text(v, "1793-forecast-edge"),
                "position text": S.place_text(v, "1793-forecast-place"), "planted German": planted}
    jobs = {}
    for name, x in controls.items():
        texts = {"X": x, **{f"JE{k}": S.swap_by(x, k, S.edge_key) for k in KS},
                 **{f"JP{k}": S.swap_by(x, k, S.place_key) for k in KS}}
        for t, lines in texts.items():
            if t != "X": S.check_by(x, lines, S.edge_key if t.startswith("JE") else S.place_key)
        merged = {t: S.merged(lines) for t, lines in texts.items()}
        merged.update({f"S{k}": T.shuffled(merged["X"], f"1793-forecast-shuffle-{k}") for k in KS})
        jobs[name] = {t: L.Text(solver, model, lines, p) for t, lines in merged.items()}
    out = {}
    for name, js in jobs.items():
        r = {t: {k: j.report()[k] for k in ("H", "spread")} for t, j in js.items()}
        out[name] = {"texts": r, "reading": reading(r["X"], [r[f"JE{k}"] for k in KS], [r[f"JP{k}"] for k in KS])}
        print(name, out[name]["reading"], {t: round(x["H"], 3) for t, x in r.items()}, flush=True)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
