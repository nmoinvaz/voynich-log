"""T1791 texts and decision rule; see results/t1791/plan.md."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import surrogate_junction as S  # noqa: E402
import t1784_lib as L  # noqa: E402
import t1786_lib as B  # noqa: E402

T = S.T
OUT = L.ROOT / "results/t1791"
KS = (1, 2, 3, 4, 5)


def setup():
    solver, p = L.Solver(), B.params()
    old = json.loads((B.OUT / "score.json").read_text())
    assert old["inputs"] == T.hashes()
    S.self_test()
    B.self_test(solver)
    return solver, p, old


def surrogates(spelled):
    """J1 to J5 of a text in raw glyph words, still spelled."""
    out = {}
    for k in KS:
        out[k] = S.swap(spelled, k)
        S.check(spelled, out[k])
    return out


def report(job):
    r = job.report()
    return {k: r[k] for k in ("H", "spread", "H_restarts", "keyed")}


def judge(v, js):
    d = {k: v["H"] - j["H"] for k, j in js.items()}
    spread = {k: max(v["spread"], j["spread"]) for k, j in js.items()}
    if all(d[k] > spread[k] for k in js): outcome = "refuted"
    elif v["H"] <= max(j["H"] for j in js.values()): outcome = "supported"
    else: outcome = "undecided"
    return {"d": d, "spread": spread, "outcome": outcome}


def table(name, v, js, res):
    md = ["| text | H | spread | keyed | d | spread_k | d above spread_k |", "|---|---:|---:|---:|---:|---:|---|",
          f"| {name} | {v['H']:+.6f} | {v['spread']:.4f} | {v['keyed']:.1%} | | | |"]
    for k, j in js.items():
        d, s = res["d"][k], res["spread"][k]
        md.append(f"| J{k} | {j['H']:+.6f} | {j['spread']:.4f} | {j['keyed']:.1%} | {d:+.4f} | {s:.4f} | "
                  f"{'yes' if d > s else 'no'} |")
    return md


def write(name, out, md):
    (OUT / f"{name}.json").write_text(json.dumps(out, indent=1) + "\n")
    (OUT / f"{name}.md").write_text("\n".join(md) + "\n")
