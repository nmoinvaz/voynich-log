"""T1793 texts and D; see results/t1793/plan.md."""
import hashlib, json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import surrogate_junction as S  # noqa: E402
import t1784_lib as L  # noqa: E402
import t1786_lib as B  # noqa: E402

T = S.T
OUT = L.ROOT / "results/t1793"
KS = (1, 2, 3, 4, 5)
BAR = .05
KINDS = {"JE": S.edge_key, "JP": S.place_key}
SOLVER_SHA = "40b437cf10e19e21137732d30c7c1d128866a1fc194644953d85a7b6bc1054cf"


def setup():
    assert hashlib.sha256(L.SOLVER.read_bytes()).hexdigest() == SOLVER_SHA
    solver, p = L.Solver(), B.params()
    old = json.loads((B.OUT / "score.json").read_text())
    assert old["inputs"] == T.hashes()
    S.self_test()
    B.self_test(solver)
    return solver, p, old


def surrogates(spelled):
    """JE1 to JE5 and JP1 to JP5 of a text in raw glyph words, still spelled."""
    out = {}
    for kind, key in KINDS.items():
        for k in KS:
            out[f"{kind}{k}"] = S.swap_by(spelled, k, key)
            S.check_by(spelled, out[f"{kind}{k}"], key)
    return out


def submit(solver, model, p, x, spelled_surrogates):
    """Jobs for a merged text "X" and its spelled surrogates."""
    texts = {"X": x, **{n: S.merged(s) for n, s in spelled_surrogates.items()}}
    return {n: L.Text(solver, model, lines, p) for n, lines in texts.items()}


def measure(jobs):
    """Every text's H, each kind's mean, sd and range, and D."""
    texts = {}
    for n, j in jobs.items():
        r = j.report()
        texts[n] = {k: r[k] for k in ("H", "spread", "H_restarts", "keyed")}
    kinds = {}
    for kind in KINDS:
        hs = [texts[f"{kind}{k}"]["H"] for k in KS]
        mean = math.fsum(hs) / len(hs)
        sd = math.sqrt(math.fsum((h - mean) ** 2 for h in hs) / (len(hs) - 1))
        kinds[kind] = {"mean": mean, "sd": sd, "low": min(hs), "high": max(hs)}
    return {"texts": texts, "kinds": kinds, "D": kinds["JE"]["mean"] - kinds["JP"]["mean"]}


def verdict(d):
    return "supported" if d > BAR else "refuted" if d < -BAR else "undecided"


def summary_row(name, m):
    e, p = m["kinds"]["JE"], m["kinds"]["JP"]
    return (f"| {name} | {m['texts']['X']['H']:+.4f} | {e['mean']:+.4f} ({e['low']:+.4f} to {e['high']:+.4f}) | "
            f"{p['mean']:+.4f} ({p['low']:+.4f} to {p['high']:+.4f}) | {m['D']:+.4f} |")


SUMMARY_HEAD = ["| text | H | edge-only mean (range) | position-only mean (range) | D |", "|---|---:|---|---|---:|"]


def detail(name, m):
    md = ["", f"## {name}", "", "| text | H | spread | keyed |", "|---|---:|---:|---:|"]
    md += [f"| {n} | {t['H']:+.6f} | {t['spread']:.4f} | {t['keyed']:.1%} |" for n, t in m["texts"].items()]
    return md


def write(name, out, md):
    (OUT / f"{name}.json").write_text(json.dumps(out, indent=1) + "\n")
    (OUT / f"{name}.md").write_text("\n".join(md) + "\n")
