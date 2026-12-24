"""Currier B against its junction-keeping surrogates: German decides, Latin and Italian beside; see
results/t1791/plan.md. Writes H only, no key."""
import json
import t1791_lib as X
from t1791_lib import L, S, T

LANGS = ("German", "Latin", "Italian")


def main():
    gate = json.loads((X.OUT / "gate.json").read_text())
    assert gate["inputs"] == T.hashes()
    assert gate["pass"], "control-failed: no surrogate of the manuscript is solved"
    solver, p, old = X.setup()
    raw, v_lines = S.raw("B"), T.voynich("B")
    assert S.merged(raw) == v_lines
    js_raw = X.surrogates(raw)
    js_lines = {k: S.merged(j) for k, j in js_raw.items()}
    changed = {}
    for k in X.KS:
        changed[k] = {name: sum(a != b for (_, x), (_, y) in zip(before, after) for a, b in zip(x, y)) / T.ntok(before)
                      for name, before, after in (("raw", raw, js_raw[k]), ("merged", v_lines, js_lines[k]))}
    out = {"inputs": T.hashes(), "params": p, "tokens": T.ntok(v_lines), "changed": changed, "languages": {}}
    md, detail = ["| language | H(V) | highest H(J_k) | smallest d less spread_k | outcome |", "|---|---:|---:|---:|---|"], []
    for lang in LANGS:
        model = L.Model(lang, solver.tmp.name)
        vj = L.Text(solver, model, v_lines, p)
        jj = {k: L.Text(solver, model, l, p) for k, l in js_lines.items()}
        v, js = X.report(vj), {k: X.report(j) for k, j in jj.items()}
        assert abs(v["H"] - old["languages"][lang]["B"]["texts"]["V"]["H"]) < 1e-9, (lang, v["H"])
        res = X.judge(v, js)
        slack = min(res["d"][k] - res["spread"][k] for k in js)
        out["languages"][lang] = {"V": v, "J": js, **res, "slack": slack}
        role = "deciding" if lang == "German" else "beside"
        md.append(f"| {lang} ({role}) | {v['H']:+.4f} | {max(j['H'] for j in js.values()):+.4f} | {slack:+.4f} | "
                  f"{res['outcome']} |")
        detail += ["", f"## {lang}, Currier B ({role})", "", *X.table("V", v, js, res)]
        print(lang, res["outcome"], round(slack, 4), flush=True)
    out["verdict"] = out["languages"]["German"]["outcome"]
    shares = ["", "Share of tokens whose word differs from V's at the same place:", "",
              "| surrogate | raw spelling | merged family |", "|---|---:|---:|"]
    shares += [f"| J{k} | {c['raw']:.1%} | {c['merged']:.1%} |" for k, c in changed.items()]
    head = ["# T1791 scores", "", f"Verdict (German): **{out['verdict']}**.", ""]
    X.write("score", out, head + md + shares + detail)


if __name__ == "__main__":
    main()
