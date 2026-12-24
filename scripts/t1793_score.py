"""Currier B's edge-only against its position-only surrogates: German decides, the rest is beside; see
results/t1793/plan.md. Writes H only, no key."""
import json, math
import t1793_lib as X
from t1793_lib import L, S, T

LANGS = ("German", "Latin", "Italian")


def shares(old, m):
    """German: each kind's share of V's excess over T1786's line shuffles, and V against the best edge-only text."""
    texts = old["languages"]["German"]["B"]["texts"]
    base = math.fsum(texts[f"S{k}"]["H"] for k in X.KS) / len(X.KS)
    v = m["texts"]["X"]["H"]
    return {"shuffle_mean": base, "kept": {k: (s["mean"] - base) / (v - base) for k, s in m["kinds"].items()},
            "V_less_highest_JE": v - m["kinds"]["JE"]["high"]}


def main():
    gate = json.loads((X.OUT / "gate.json").read_text())
    assert gate["inputs"] == T.hashes()
    assert gate["pass"], "control-failed: no surrogate of the manuscript is solved"
    solver, p, old = X.setup()
    raw, v_lines = S.raw("B"), T.voynich("B")
    assert S.merged(raw) == v_lines
    js = X.surrogates(raw)
    changed = {n: sum(a != b for (_, x), (_, y) in zip(raw, j) for a, b in zip(x, y)) / T.ntok(raw) for n, j in js.items()}
    out = {"inputs": T.hashes(), "params": p, "tokens": T.ntok(v_lines), "changed": changed, "languages": {}}
    md, detail = X.SUMMARY_HEAD[:], []
    for lang in LANGS:
        model = L.Model(lang, solver.tmp.name)
        m = X.measure(X.submit(solver, model, p, v_lines, js))
        assert abs(m["texts"]["X"]["H"] - old["languages"][lang]["B"]["texts"]["V"]["H"]) < 1e-9, lang
        out["languages"][lang] = {**m, "outcome": X.verdict(m["D"])}
        role = "deciding" if lang == "German" else "beside"
        md.append(X.summary_row(f"{lang} V ({role})", m))
        detail += X.detail(f"{lang}, Currier B ({role})", m)
        print(lang, X.verdict(m["D"]), round(m["D"], 4), flush=True)

    layout = T.take(raw, T.NSTRETCH)
    model = L.Model("German", solver.tmp.name)
    assert T.ntok(layout) == T.NSTRETCH == len(model.stretch["gate"])
    spelled, fams, _ = S.plant_raw(model.stretch["gate"], layout, T.chain(), "1793-German-7")
    m = X.measure(X.submit(solver, model, p, fams, X.surrogates(spelled)))
    out["planted"] = {**m, "outcome": X.verdict(m["D"])}
    md.append(X.summary_row("planted German (beside)", m))
    detail += X.detail("planted German (beside)", m)
    print("planted", round(m["D"], 4), flush=True)

    out["shares"] = shares(old, out["languages"]["German"])
    out["verdict"] = out["languages"]["German"]["outcome"]
    s = out["shares"]
    beside = ["", "German, Currier B (beside):", "", "| value | number |", "|---|---:|",
              f"| mean H of T1786's line shuffles S1 to S5 | {s['shuffle_mean']:+.6f} |",
              f"| share of V's excess over them kept, edge-only | {s['kept']['JE']:.1%} |",
              f"| share of V's excess over them kept, position-only | {s['kept']['JP']:.1%} |",
              f"| H(V) minus the highest H(JE_k) | {s['V_less_highest_JE']:+.4f} |",
              "", "Standard deviation of H between the 5 surrogates of one kind:", "",
              "| text | edge-only | position-only |", "|---|---:|---:|"]
    for name, m in [*out["languages"].items(), ("planted German", out["planted"])]:
        beside.append(f"| {name} | {m['kinds']['JE']['sd']:.4f} | {m['kinds']['JP']['sd']:.4f} |")
    beside += ["", "Share of raw words that differ from V's at the same place:", "", "| k | edge-only | position-only |",
               "|---:|---:|---:|"]
    beside += [f"| {k} | {changed[f'JE{k}']:.1%} | {changed[f'JP{k}']:.1%} |" for k in X.KS]
    head = ["# T1793 scores", "", f"Verdict (German, D = {out['languages']['German']['D']:+.4f}): **{out['verdict']}**.", ""]
    X.write("score", out, head + md + beside + detail)


if __name__ == "__main__":
    main()
