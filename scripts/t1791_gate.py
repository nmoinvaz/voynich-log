"""Positive and negative controls on planted German; see results/t1791/plan.md. Solves no manuscript text."""
import t1791_lib as X
from t1791_lib import L, S, T

SEEDS = (7, 8, 9)


def main():
    solver, p, _ = X.setup()
    model = L.Model("German", solver.tmp.name)
    layout = T.take(S.raw("B"), T.NSTRETCH)
    assert T.ntok(layout) == T.NSTRETCH == len(model.stretch["gate"])
    gl = T.chain()
    jobs = {}
    for seed in SEEDS:
        spelled, fams, _ = S.plant_raw(model.stretch["gate"], layout, gl, f"1791-German-{seed}")
        null = S.swap(spelled, 0)
        S.check(spelled, null)
        for name, text, raw in (("planted", fams, spelled), ("null", S.merged(null), null)):
            js = X.surrogates(raw)
            jobs[name, seed] = (L.Text(solver, model, text, p),
                                {k: L.Text(solver, model, S.merged(j), p) for k, j in js.items()})
    out = {"inputs": T.hashes(), "params": p, "controls": {}}
    md, detail = ["| control | seed | H | highest surrogate H | smallest d less spread_k | outcome | pass |",
                  "|---|---:|---:|---:|---:|---|---|"], []
    for (name, seed), (vj, jj) in jobs.items():
        v, js = X.report(vj), {k: X.report(j) for k, j in jj.items()}
        res = X.judge(v, js)
        ok = res["outcome"] == "refuted" if name == "planted" else res["outcome"] != "refuted"
        slack = min(res["d"][k] - res["spread"][k] for k in js)
        out["controls"].setdefault(name, {})[seed] = {"V": v, "J": js, **res, "slack": slack, "pass": ok}
        md.append(f"| {name} | {seed} | {v['H']:+.4f} | {max(j['H'] for j in js.values()):+.4f} | {slack:+.4f} | "
                  f"{res['outcome']} | {'yes' if ok else 'no'} |")
        detail += ["", f"## {name}, seed {seed}", "", *X.table(name, v, js, res)]
        print(name, seed, res["outcome"], round(slack, 4), ok, flush=True)
    out["pass"] = all(c["pass"] for d in out["controls"].values() for c in d.values())
    head = ["# T1791 gate", "", "Planted text passes if refuted; the null J0 passes if not refuted. All 6 must pass.", "",
            f"Gate: **{'pass' if out['pass'] else 'fail'}**.", ""]
    X.write("gate", out, head + md + detail)


if __name__ == "__main__":
    main()
