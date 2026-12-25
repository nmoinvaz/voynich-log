"""T1812 driver for gibbs_t1812 on the T580 tune cipher with blind splits. Plan: results/t1812/plan.md.

Phases: digest (hash of the problem sent to the solver), replay, calibrate, score, summary. No phase reads a
benchmark target or manuscript text.

Usage: t1812_run.py REPO BIBLES WORK DL OUTDIR PHASE
"""
import hashlib, json, math, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1801_run as G  # noqa: E402

ROOT = HERE.parent
BIN = ROOT / "gibbs_t1812" / "target" / "release" / "gibbs_t1812"
ROUND2 = ROOT / "results" / "t1801" / "round2" / "states" / "blind_seed5.txt"
VARIANTS = ("base", "start", "exchange")
SEEDS, RESTARTS, CAL_SEED, CAL_N = range(6, 12), 4, 99, 300
SWEEPS, T0, HOLD, GREEDY, SWAPS = 1000, 5, 200, 50, 10
REPLICAS, TMAX, WORKERS = 4, 5.0, 2


def body(prob, variant, seed, n, start_only=False):
    if variant == "exchange":
        sweeps, t0, hold, options = n, 1, 0, [f"R {REPLICAS} {TMAX}"]
    else:
        sweeps, t0, hold, options = SWEEPS, T0, HOLD, ["F"] if variant == "start" else []
    greedy = GREEDY
    if start_only:
        sweeps, hold, greedy = 0, 0, 0
    head, tail = G.text(prob, sweeps, t0, hold, greedy, seed, swaps=SWAPS).rsplit("\nI\n", 1)
    return "\n".join([head, *options, "I", tail])


def run(work, name, text):
    """One solver process: its report and its CPU and wall seconds."""
    (work / f"{name}.in").write_text(text)
    began = time.time()
    with open(work / f"{name}.in", "rb") as i, open(work / f"{name}.out", "wb") as o, open(work / f"{name}.err", "wb") as e:
        p = subprocess.Popen([BIN, "solve"], stdin=i, stdout=o, stderr=e)
        _, status, used = os.wait4(p.pid, 0)
        p.returncode = os.waitstatus_to_exitcode(status)
    assert p.returncode == 0, (name, p.returncode, (work / f"{name}.err").read_text()[-500:])
    (work / f"{name}.in").write_bytes(b"")
    return (work / f"{name}.out").read_bytes(), used.ru_utime + used.ru_stime, time.time() - began


def parsed(report):
    rows = dict(line.split(" ", 1) for line in report.decode().splitlines())
    lm, crp, prior = map(float, rows["parts"].split())
    best, greedy = map(int, rows["sweeps"].split())
    got = dict(joint=float(rows["joint"]), lm=lm, crp=crp, prior=prior, best_sweep=best, greedy_sweeps=greedy,
               choice=[int(x) for x in rows["choice"].split()], key=[int(x) for x in rows["key"].split()])
    return got, [int(x) for x in rows["exchange"].split()] if "exchange" in rows else None


def restart(prob, work, od, n, job):
    seed, r, variant = job
    name = f"{variant}_s{seed}_r{r}"
    said = G.restart_seed("blind", seed, r)
    start, _ = parsed(run(work, name + "_start", body(prob, variant, said, n, True))[0])
    report, cpu, wall = run(work, name, body(prob, variant, said, n))
    got, exchange = parsed(report)
    s, at = G.scored(prob, got), G.scored(prob, start)
    row = dict(variant=variant, seed=seed, restart=r, **{k: got[k] for k in ("joint", "lm", "crp", "prior", "best_sweep", "greedy_sweeps")},
               units_in_use=sum(c >= 0 for c in got["key"]), acc=s["acc"], split_match=s["split_match"], start_acc=at["acc"],
               start_joint=start["joint"], exchange=exchange, sha256=hashlib.sha256(report).hexdigest())
    if s["acc"] >= .5:
        (od / "states").mkdir(exist_ok=True)
        (od / "states" / f"{name}.txt").write_bytes(report)
    return row, dict(variant=variant, seed=seed, restart=r, cpu=round(cpu, 2), wall=round(wall, 2))


def key(row):
    return row["seed"], row["restart"], VARIANTS.index(row["variant"])


def write_rows(path, rows):
    path.write_text("".join(json.dumps(r) + "\n" for r in sorted(rows, key=key)))


def read_rows(path):
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


def score(prob, work, od):
    n = json.loads((ROOT / "results" / "t1812" / "calibration.json").read_text())["n"]
    rows, cpu = read_rows(od / "rows.jsonl"), read_rows(od / "cpu.jsonl")
    done = {key(r) for r in rows}
    jobs = [(s, r, v) for s in SEEDS for r in range(RESTARTS) for v in VARIANTS]
    with ThreadPoolExecutor(WORKERS) as ex:
        for row, used in ex.map(lambda j: restart(prob, work, od, n, j), [j for j in jobs if (j[0], j[1], VARIANTS.index(j[2])) not in done]):
            rows.append(row)
            cpu.append(used)
            write_rows(od / "rows.jsonl", rows)
            write_rows(od / "cpu.jsonl", cpu)
            print(f"{row['variant']} seed {row['seed']} restart {row['restart']}: joint {row['joint']:.1f} acc {row['acc']:.4f} "
                  f"start {row['start_acc']:.4f} cpu {used['cpu']:.0f}s", flush=True)


def calibrate(prob, work, od):
    jobs = [(v, r) for r in (0, 1) for v in ("base", "exchange")]

    def one(job):
        v, r = job
        _, cpu, wall = run(work, f"cal_{v}_{r}", body(prob, v, G.restart_seed("blind", CAL_SEED, r), CAL_N))
        return dict(variant=v, restart=r, cpu=round(cpu, 2), wall=round(wall, 2))

    with ThreadPoolExecutor(WORKERS) as ex:
        rows = list(ex.map(one, jobs))
    mean = {v: sum(r["cpu"] for r in rows if r["variant"] == v) / 2 for v in ("base", "exchange")}
    res = dict(n=round(CAL_N * mean["base"] / mean["exchange"] / 10) * 10, calibration_n=CAL_N, mean_cpu=mean, rows=rows)
    (od / "calibration.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res))


def replay(prob, work, od):
    report, cpu, wall = run(work, "replay", body(prob, "base", G.restart_seed("blind", 5, 0), 0))
    kept = ROUND2.read_bytes()
    got, _ = parsed(report)
    res = dict(state=str(ROUND2.relative_to(ROOT)), identical=report == kept, sha256=hashlib.sha256(report).hexdigest(),
               stored_sha256=hashlib.sha256(kept).hexdigest(), joint=got["joint"], **G.scored(prob, got))
    (od / "replay.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res), f"cpu {cpu:.0f}s")
    return res["identical"]


def fisher(a, b, n):
    """One-sided: the chance of at least `a` successes in the first of two groups of `n`, given a + b in all."""
    return sum(math.comb(n, i) * math.comb(n, a + b - i) for i in range(a, min(n, a + b) + 1)) / math.comb(2 * n, a + b)


def summary(prob, work, od):
    rows, cpu = read_rows(od / "rows.jsonl"), read_rows(od / "cpu.jsonl")
    out = {}
    for v in VARIANTS:
        mine = [r for r in rows if r["variant"] == v]
        secs = sum(r["cpu"] for r in cpu if r["variant"] == v)
        hits = sum(r["acc"] >= .5 for r in mine)
        top = max(mine, key=lambda r: r["joint"])
        out[v] = dict(restarts=len(mine), successes=hits, share=hits / len(mine), cpu_hours=secs / 3600, per_cpu_hour=hits / (secs / 3600),
                      mean_cpu=secs / len(mine), best_joint=top["joint"], best_joint_acc=top["acc"], best_acc=max(r["acc"] for r in mine),
                      largest_start_acc=max(r["start_acc"] for r in mine))
        if v == "exchange":
            out[v]["exchange_rate"] = sum(r["exchange"][0] for r in mine) / sum(r["exchange"][1] for r in mine)
    for v in VARIANTS[1:]:
        out[v]["fisher_p_over_base"] = fisher(out[v]["successes"], out["base"]["successes"], out[v]["restarts"])
        out[v]["cpu_over_base"] = out[v]["cpu_hours"] / out["base"]["cpu_hours"] - 1
        out[v]["better"] = out[v]["per_cpu_hour"] > out["base"]["per_cpu_hour"] and out[v]["fisher_p_over_base"] < .05
    (od / "summary.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    repo, bib, work, dl, od = (Path(a).resolve() for a in sys.argv[1:6])
    od.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    prob = G.blind_problem(G.Ctx(repo, bib, dl, work, od, WORKERS))
    phase = sys.argv[6]
    if phase == "digest":
        print(hashlib.sha256(body(prob, "base", 0, 0).encode()).hexdigest())
    elif phase == "replay":
        sys.exit(0 if replay(prob, work, od) else 3)
    else:
        dict(calibrate=calibrate, score=score, summary=summary)[phase](prob, work, od)
