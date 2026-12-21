"""T466, exploratory (added after scoring): does any of the 72 settings pass all four gates on B?
Usage: t466_b_all.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t466_unfitted as U  # noqa: E402


def score(job):
    T = U.run("Latin", "B", *job); U.save(T, f"{U.name(*job)}_latin_B"); return job, U.N.gate(T)


if __name__ == "__main__":
    U.setup(); t = U.N.gate(U.V["B"])
    res = dict(multiprocessing.get_context("fork").Pool(2).map(score, U.GRID, 1))
    passed = {j: U.N.passes(res[j], t) for j in U.GRID}
    md = ["## T466 exploratory: all 72 settings on B", "", f"| Setting | {U.N.HEAD} | Passed |", "|---|" + "---:|" * 6, f"| Voynich B | {U.N.row(t)} | - |"]
    md += [f"| {U.name(*j)} | {U.N.row(res[j], t)} | {sum(passed[j].values())} |" for j in U.GRID]
    md += ["", "Settings passing each gate: " + ", ".join(f"{k} {sum(p[k] for p in passed.values())}" for k in ("edge", "single", "h2", "reset")),
           f"Settings passing all four: {[U.name(*j) for j in U.GRID if all(passed[j].values())] or 'none'}"]
    (U.OUT / "b_all.md").write_text("\n".join(md) + "\n"); print("\n".join(md[-2:]))
    json.dump({U.name(*j): res[j] for j in U.GRID}, open(U.OUT / "b_all.json", "w"), indent=1)

    # T448 traits for anything that passes, and ten further seeds of it
    for j in [j for j in U.GRID if all(passed[j].values())]:
        V = U.V["B"]; T = U.run("Latin", "B", *j)
        r, v = (U.T448.measures(x, U.T448.SEED) for x in (T, V))
        missed = U.T448.misses(r, v)
        R = []
        for seed in range(1, 11):
            T = U.run("Latin", "B", *j, seed=seed); U.save(T, f"{U.name(*j)}_seed{seed:02d}_latin_B"); R.append(U.N.gate(T))
        ps = [U.N.passes(x, t) for x in R]
        more = [f"{U.name(*j)}: T448 traits missed on B {len(missed)} ({', '.join(missed)}); ten further seeds pass "
                + ", ".join(f"{k} {sum(p[k] for p in ps)}" for k in ps[0]) + f", all four {sum(all(p.values()) for p in ps)}"]
        with open(U.OUT / "b_all.md", "a") as f: f.write("\n" + more[0] + "\n")
        print(more[0])
