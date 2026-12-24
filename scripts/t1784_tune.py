"""Choose lambda, moves and temperatures on planted development text; see results/t1784/plan.md."""
import json
import t1784_lib as L
from t1784_lib import T

GRID = [(lam, moves, t0, t1) for moves in (5_000_000, 20_000_000) for t0, t1 in ((3, .3), (10, .5), (30, 1))
        for lam in (.5, 1, 2)]


def truth_reset(model, cipher, truth, key):
    """The solved key with every family of an in-vocabulary word reset to that word."""
    out = dict(key)
    for w, t in zip((w for _, l in cipher for w in l), truth):
        if w in out and t in model.index: out[w] = model.index[t]
    return out


def main():
    solver, gl = L.Solver(), T.chain()
    L.self_test(solver)
    models = {lang: L.Model(lang, solver.tmp.name) for lang in T.LANGS}
    data = {lang: L.planted(models[lang], "dev", gl, "dev") for lang in T.LANGS}
    jobs = {(p, lang): solver.submit(models[lang], data[lang][0], p, restarts=4) for p in GRID for lang in T.LANGS}
    rows, detail = [], []
    for p in GRID:
        recovery = {}
        for lang in T.LANGS:
            model, (cipher, truth) = models[lang], data[lang]
            res = [j.result() for j in jobs[p, lang]]
            b = res[L.best(res)]
            recovery[lang] = T.recovery(model, cipher, truth, b["key"])[0]
            reset = L.objective(model, cipher, p, truth_reset(model, cipher, truth, b["key"]))
            detail.append({"params": p, "language": lang, "recovery": recovery[lang],
                           "rank_recovery": T.recovery(model, cipher, truth, L.rank_key(cipher))[0],
                           "objective_solved": b["obj"], "objective_truth_reset": reset})
        rows.append({"lambda": p[0], "moves": p[1], "t0": p[2], "t1": p[3], "recovery": recovery,
                     "mean": sum(recovery.values()) / len(recovery)})
        print(p, {k: round(v, 3) for k, v in recovery.items()}, flush=True)
    win = min(rows, key=lambda r: (-r["mean"], r["moves"], abs(r["lambda"] - 1), r["t0"]))
    md = ["# T1784 tuning on planted development text", "",
          "| lambda | moves | t0 | t1 | Latin | Italian | German | mean |", "|---:|---:|---:|---:|---:|---:|---:|---:|"]
    md += [f"| {r['lambda']} | {r['moves']:,} | {r['t0']} | {r['t1']} | "
           + " | ".join(f"{r['recovery'][x]:.3f}" for x in T.LANGS) + f" | {r['mean']:.3f} |" for r in rows]
    md += ["", f"Winner: lambda {win['lambda']}, moves {win['moves']:,}, t0 {win['t0']}, t1 {win['t1']}.", "",
           "## The winner against the rank key and the true words (not deciding)", "",
           "| language | recovery | rank key recovery | objective, solved | objective, true words reset |",
           "|---|---:|---:|---:|---:|"]
    best = (win["lambda"], win["moves"], win["t0"], win["t1"])
    md += [f"| {d['language']} | {d['recovery']:.3f} | {d['rank_recovery']:.3f} | {d['objective_solved']:,.0f} | "
           f"{d['objective_truth_reset']:,.0f} |" for d in detail if tuple(d["params"]) == best]
    out = {"inputs": T.hashes(), "winner": win, "rows": rows, "detail": detail}
    (L.OUT / "tune.json").write_text(json.dumps(out, indent=1) + "\n")
    (L.OUT / "tune.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
