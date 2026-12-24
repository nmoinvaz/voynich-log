"""Choose lambda, temperatures and moves on planted development text; see results/t1777/plan.md."""
import json
import t1777_lib as T

LAMBDA, TEMPS, MOVES = (.5, 1, 2), ((3, .3), (10, .5), (30, 1)), (5000000, 20000000)


def main():
    T.self_test()
    solver, gl = T.Solver(), T.chain()
    data = []
    for lang in T.LANGS:
        model = T.Model(lang, "words", solver.tmp.name)
        data.append((model, *T.planted(model, 0, gl, "dev")))
    grid = [(lam, moves, t0, t1) for moves in MOVES for t0, t1 in TEMPS for lam in LAMBDA]
    jobs = {(p, m.lang): solver.submit(m, cipher, p, 4) for p in grid for m, cipher, _ in data}
    rows = []
    for p in grid:
        rec = {}
        for m, cipher, truth in data:
            res = [j.result() for j in jobs[p, m.lang]]
            rec[m.lang] = T.recovery(m, cipher, truth, res[T.best(res)]["key"])[0]
        rows.append({"lambda": p[0], "moves": p[1], "t0": p[2], "t1": p[3], "recovery": rec, "mean": sum(rec.values()) / 3})
        print(rows[-1], flush=True)
    win = min(rows, key=lambda r: (-r["mean"], r["moves"], abs(r["lambda"] - 1), r["t0"]))
    T.OUT.mkdir(parents=True, exist_ok=True)
    (T.OUT / "tune.json").write_text(json.dumps({"inputs": T.hashes(), "rows": rows, "winner": win}, indent=1) + "\n")
    md = ["# T1777 tuning on planted development text", "",
          "| lambda | moves | t0 | t1 | Latin | Italian | German | mean |", "|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        md.append(f"| {r['lambda']} | {r['moves']:,} | {r['t0']} | {r['t1']} | "
                  + " | ".join(f"{r['recovery'][x]:.3f}" for x in T.LANGS) + f" | {r['mean']:.3f} |")
    md += ["", f"Winner: lambda {win['lambda']}, moves {win['moves']:,}, t0 {win['t0']}, t1 {win['t1']}."]
    (T.OUT / "tune.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
