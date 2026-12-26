"""T1821 gate dry run, decoys: the T580 tune cipher with its units shuffled within lines, and Timm's generator text,
each solved blind by gibbs_t1801 at round 2's schedule. Plan: results/t1821/degrade/plan.md.

Usage: t1821_decoy.py REPO BIBLES WORK DL OUTDIR replay|solve|report|repeat
The binary is WORK/target/release/gibbs_t1801; Timm's long text is WORK/timm/long.txt. A report already in WORK is not
solved again.
"""
import hashlib
import json
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1801_run as R  # noqa: E402
import t1821_score as S  # noqa: E402

L, H = R.L, R.H
T0, SWEEPS = 5, 1000
ARMS, SEEDS, RESTARTS, WORKERS, NWORDS = ("shuffle", "timm"), (1, 2, 3), 8, 2, 23000


def records():
    lines, n = [], 0
    for text in R.TUNE.read_text().splitlines():
        ln = json.loads(text)[:NWORDS - n]
        if ln:
            lines.append(ln)
            n += len(ln)
    return lines


def shuffled(recs):
    """Within each line, permute the units of one role among that role's slots (T1810's decoy)."""
    rnd, out = random.Random("1821-shuffle"), []
    for ln in recs:
        new = [[None] * len(w) for w in ln]
        for role in "PSU":
            slots = [(i, j) for i, w in enumerate(ln) for j, u in enumerate(w) if u[0] == role]
            got = [ln[i][j] for i, j in slots]
            rnd.shuffle(got)
            for (i, j), u in zip(slots, got):
                new[i][j] = u
        assert all(u is not None for w in new for u in w), "a unit has a role other than P, S or U"
        out.append(new)
    return out


def lines_of(work, name):
    if name == "timm":
        words = [w for t in (work / "timm" / "long.txt").read_text().splitlines() if not t.startswith("#") for w in t.split()]
        assert len(words) >= NWORDS, "Timm's text is too short"
        out, n = [], 0
        for t in (work / "timm" / "long.txt").read_text().splitlines():
            ln = [] if t.startswith("#") else t.split()[:NWORDS - n]
            if ln:
                out.append(ln)
                n += len(ln)
        return out
    recs = records() if name == "clean" else shuffled(records())
    return [["".join(u[1] for u in w) for w in ln] for ln in recs]


def problem(ctx, lines):
    gwords = [tuple(H.G.findall(w)) for ln in lines for w in ln]
    assert ["".join(g) for g in gwords] == [w for ln in lines for w in ln]
    glyphs = len({g for w in gwords for g in w})
    return R.problem(ctx, gwords, L.options, lambda u: u[0], R.glyph_count, glyphs, R.Q_TWO, [], []), len(gwords)


def body(prob, seed):
    return R.text(prob, SWEEPS, T0, R.HOLD, R.GREEDY, seed, swaps=R.SWAPS)


def seed_of(arm, seed, restart):
    return int.from_bytes(hashlib.sha256(f"1821-{arm}-{seed}-{restart}".encode()).digest()[:8], "big")


def parse(report):
    rows = dict(line.split(" ", 1) for line in report.splitlines())
    return dict(joint=float(rows["joint"]), letters=rows["letters"], key=[int(x) for x in rows["key"].split()])


def replay(ctx, work, od):
    """P3: T1801's blind seed 5 restart 0, byte for byte."""
    prob, _ = problem(ctx, lines_of(work, "clean"))
    got = R.binary("solve", body(prob, R.restart_seed("blind", 5, 0)))
    stored = HERE.parent / "results" / "t1801" / "round2" / "states" / "blind_seed5.txt"
    res = dict(control="P3 replay of T1801 blind seed 5 restart 0", passed=got["report"].encode() == stored.read_bytes(),
               joint=got["joint"])
    (od / "replay.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res))
    return res["passed"]


def path_of(work, job):
    return work / "reports" / f"{job[0]}-{job[1]}-{job[2]}.txt"


def solve(ctx, work):
    jobs = [(a, s, r) for s in SEEDS for r in range(RESTARTS) for a in ARMS]
    probs = {a: problem(ctx, lines_of(work, a))[0] for a in ARMS}
    (work / "reports").mkdir(exist_ok=True)

    def one(job):
        path = path_of(work, job)
        if path.exists():
            return
        t = time.time()
        got = R.binary("solve", body(probs[job[0]], seed_of(*job)))
        part = path.with_suffix(".part")
        part.write_text(got["report"])
        part.rename(path)
        print(f"{job[0]} seed {job[1]} restart {job[2]}: joint {got['joint']:.1f} {time.time() - t:.0f}s", flush=True)

    with ThreadPoolExecutor(WORKERS) as ex:
        list(ex.map(one, jobs))


def report(ctx, work, od, scorer):
    """Rows for every restart; the state with the highest joint of each decoy and seed is stored and scored."""
    (od / "states").mkdir(exist_ok=True)
    rows, problems = [], {}
    for arm in ARMS:
        prob, words = problem(ctx, lines_of(work, arm))
        problems[arm] = dict(sha256=hashlib.sha256(body(prob, 0).encode()).hexdigest(), words=words, unit_types=len(prob["units"]),
                             word_types=len(prob["types"]), glyphs=prob["glyphs"])
        for s in SEEDS:
            got = []
            for r in range(RESTARTS):
                raw = path_of(work, (arm, s, r)).read_bytes()
                g = parse(raw.decode())
                n = len(g["letters"])
                got.append((g["joint"], raw, dict(arm=arm, seed=s, restart=r, joint=g["joint"], units=n,
                                                 joint_per_unit=g["joint"] / n, units_in_use=sum(c >= 0 for c in g["key"]),
                                                 state_sha256=hashlib.sha256(raw).hexdigest(), **scorer.share(g["letters"]))))
            best = max(range(RESTARTS), key=lambda i: got[i][0])
            (od / "states" / f"{arm}_seed{s}.txt").write_bytes(got[best][1])
            rows += [dict(row, kept=i == best) for i, (_, _, row) in enumerate(got)]
    (od / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (od / "problems.json").write_text(json.dumps(problems, indent=1) + "\n")
    for r in rows:
        if r["kept"]:
            print(json.dumps(r))


def repeat(ctx, work, od):
    """Solve each kept restart again and compare it with the stored state, byte for byte."""
    kept = [r for r in map(json.loads, (od / "runs.jsonl").read_text().splitlines()) if r["kept"]]
    probs = {a: problem(ctx, lines_of(work, a))[0] for a in ARMS}

    def one(r):
        got = R.binary("solve", body(probs[r["arm"]], seed_of(r["arm"], r["seed"], r["restart"])))
        stored = (od / "states" / f"{r['arm']}_seed{r['seed']}.txt").read_bytes()
        return dict(arm=r["arm"], seed=r["seed"], restart=r["restart"], identical=got["report"].encode() == stored)

    with ThreadPoolExecutor(WORKERS) as ex:
        rows = list(ex.map(one, kept))
    (od / "repeat.json").write_text(json.dumps(rows, indent=1) + "\n")
    print(json.dumps(rows))
    return all(r["identical"] for r in rows)


def main():
    repo, bib, work, dl, od = (Path(a).resolve() for a in sys.argv[1:6])
    phase = sys.argv[6]
    od.mkdir(parents=True, exist_ok=True)
    R.BIN = work / "target" / "release" / "gibbs_t1801"
    ctx = R.Ctx(repo, bib, dl, work, od, WORKERS)
    ctx.dl_dir = dl
    if phase == "replay":
        return 0 if replay(ctx, work, od) else 3
    assert json.loads((od / "replay.json").read_text())["passed"], "the replay has not passed"
    if phase == "repeat":
        return 0 if repeat(ctx, work, od) else 3
    if phase == "solve":
        solve(ctx, work)
    else:
        assert phase == "report"
        report(ctx, work, od, S.Scorer(bib, ctx.dl_dir))
    return 0


if __name__ == "__main__":
    sys.exit(main())
