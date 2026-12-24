"""Edge-only and position-only controls with no message; see results/t1793/plan.md. Solves no surrogate of the
manuscript."""
import t1793_lib as X
from t1793_lib import L, S, T

CONTROLS = (("junction text", "edge", S.junction_text, 1), ("position text", "place", S.place_text, -1))


def main():
    solver, p, _ = X.setup()
    model = L.Model("German", solver.tmp.name)
    raw = S.raw("B")
    jobs = {}
    for name, short, make, sign in CONTROLS:
        for s in (1, 2):
            text = make(raw, f"1793-gate-{short}-{s}")
            jobs[f"{name} {s}"] = sign, X.submit(solver, model, p, S.merged(text), X.surrogates(text))
    out = {"inputs": T.hashes(), "params": p, "controls": {}}
    md, detail = ["| control | bar on D | D | pass |", "|---|---:|---:|---|"], []
    rows = []
    for name, (sign, j) in jobs.items():
        m = X.measure(j)
        ok = sign * m["D"] > X.BAR
        out["controls"][name] = {**m, "sign": sign, "pass": ok}
        md.append(f"| {name} | {'above +.05' if sign > 0 else 'below -.05'} | {m['D']:+.4f} | {'yes' if ok else 'no'} |")
        rows.append(X.summary_row(name, m))
        detail += X.detail(name, m)
        print(name, round(m["D"], 4), ok, flush=True)
    out["pass"] = all(c["pass"] for c in out["controls"].values())
    head = ["# T1793 gate", "", f"Gate: **{'pass' if out['pass'] else 'fail'}**, 4 of 4 needed.", ""]
    X.write("gate", out, head + md + [""] + X.SUMMARY_HEAD + rows + detail)


if __name__ == "__main__":
    main()
