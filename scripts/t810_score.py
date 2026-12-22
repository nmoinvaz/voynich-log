"""T810 score phase: calls each panel and label pool against its size's bars, then applies the plan's overall rule."""
import collections, hashlib, json
from pathlib import Path
import numpy as np
import t810_register as r


def need(out):
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    miss = [f"gate_{a}_{v}" for a in r.READINGS for v in r.VARIANTS if not (out / f"gate_{a}_{v}.json").exists()]
    if miss: raise SystemExit(f"files missing: {miss}")


def score_reading(ivtff, out, reading, variant):
    ref, panels, labels, qs = r.load(Path(ivtff) / r.FILE[reading], variant)
    g = json.loads((out / f"gate_{reading}_{variant}.json").read_text()); mod = r.Model(ref); rows = {}
    units = [(p, "panel", r.flat(ls)) for p, ls in panels.items()] + [(f"labels Q={q}", "labels", w) for q, w in sorted(labels.items()) if len(w) >= r.MINW]
    for name, kind, w in units:
        n = len(w); lp = mod.logp(w); d = float(np.mean(lp[0] - lp[1])); hA, hB = float(-np.mean(lp[0])), float(-np.mean(lp[1]))
        gs = g["sizes"][str(n)]
        rows[name] = dict(kind=kind, n=n, delta=d, hA=hA, hB=hB, testable=gs["testable"], call=r.call(d, hA, hB, gs["bars"]), bars=gs["bars"])
    return rows


def overall(res, gates):
    base = res["ZL3b", "base"]; pan = [p for p, v in base.items() if v["kind"] == "panel"]
    ok = [p for p in pan if base[p]["testable"]]
    if len(ok) * 2 < len(pan): return "untestable", ok
    ctl = [g for g in gates.values() if g]
    if not all(g["control_pass"] for g in ctl): return "control-failed", ok
    def same(p, want):
        cs = [res[k].get(p, {}).get("call") for k in res]
        return all(c in want for c in cs) and len(set(cs)) == 1
    if sum(same(p, ("A-like", "B-like")) for p in ok) >= .8 * len(ok): return "assignable", ok
    both = sum(res["ZL3b", "base"][p]["call"] == "outside both" and res["IT2a", "base"].get(p, {}).get("call") == "outside both" for p in ok)
    if both >= .5 * len(ok): return "outside both", ok
    return "mixed", ok


def control_pass(g):
    sz = list(g["sizes"].values())
    m = lambda k: float(np.mean([s["control"][k] for s in sz]))
    return dict(vulgate_A=m("vulgate_A"), pliny_B=m("pliny_B"), apicius_out=m("apicius_out"),
                control_pass=min(m("vulgate_A"), m("pliny_B"), m("apicius_out")) >= r.POWER)


def gate_state(out):
    """Verdict from the gate files alone: control-failed, untestable, or None when panels may be scored."""
    g = {(a, v): json.loads((out / f"gate_{a}_{v}.json").read_text()) for a in r.READINGS for v in r.VARIANTS}
    ctl = {f"{a}|{v}": control_pass(x) for (a, v), x in g.items()}
    if not all(c["control_pass"] for c in ctl.values()): return "control-failed", ctl
    base = g["ZL3b", "base"]; pan = [n for n in base["panels"].values()]
    if 2 * sum(base["sizes"][str(n)]["testable"] for n in pan) < len(pan): return "untestable", ctl
    return None, ctl


def run(ivtff, dl, out):
    need(out); state, ctl = gate_state(out)
    if state:
        (out / "score.json").write_text(json.dumps(dict(verdict=state, scored=False, controls=ctl), indent=1, sort_keys=True) + "\n")
        print(state, "no panel scored"); return
    res = {}
    for a in r.READINGS:
        for v in r.VARIANTS: res[a, v] = score_reading(ivtff, out, a, v)
    gates = {tuple(k.split("|")): c for k, c in ctl.items()}
    verdict, ok = overall(res, gates)
    ser = {f"{a}|{v}": rows for (a, v), rows in res.items()}
    (out / "score.json").write_text(json.dumps(dict(verdict=verdict, scored=True, testable_panels=ok, calls=ser, controls=ctl),
                                               indent=1, sort_keys=True) + "\n")
    print(verdict, len(ok), "testable panels")
