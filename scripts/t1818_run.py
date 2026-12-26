"""T1818: runs gibbs_t1818 on T1814's ciphers and scores it. Plan: results/t1818/plan.md.

Usage: t1818_run.py REPO BIBLES DL SCRATCH OUT PHASE [PASS]
PHASE: control | tune | main (PASS 0 or 1) | score. Reports and logs go to SCRATCH, which stays outside the repo."""
import collections, hashlib, json, math, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1814_prep as B  # noqa: E402
import t1801_score as Q  # noqa: E402

G = B.G
NORM = G.O.NORM
BIN = HERE.parent / "gibbs_t1818" / "target" / "release" / "gibbs_t1818"
T1814 = HERE.parent / "results" / "t1814"
PENALTY = 100
T0, SWEEPS, HOLD, GREEDY = 3, 100, 100, 50  # stage 2
SEEDS, TUNE_SEEDS = (7, 8, 9), (1, 2, 3)
PER_SEED = dict(c_true=4, c_blind=8, a_blind=8)
TUNE = ((1, 1, 100), (3, 100, 100), (6, 200, 100))
WORKERS = 2


def setup(repo, bib, dl, scratch, out):
    ctx = G.Ctx(repo, bib, dl, scratch, out, 1)
    cs = B.ciphers(repo)
    want = dict(line.split() for line in (T1814 / "problems.sha256").read_text().splitlines())
    probs = {}
    assert hashlib.sha256(ctx.train.encode()).hexdigest() == want["train"], "training text differs from T1814's"
    for name in ("a_blind", "a_true", "c_blind", "c_true"):
        c, mode = name.split("_")
        probs[name] = B.problem(ctx, cs[c], mode)
        head, tail = B.files(name, ("solve", probs[name], None, B.SWEEPS), ctx.train)
        assert hashlib.sha256((head + tail).encode()).hexdigest() == want[name], f"{name} differs from T1814's problem"
    return ctx, cs, probs


def stage1(prob, seed, state=None):
    """A problem with round 2's schedule; with a state, stage 1 does nothing and hands it on."""
    if state is None:
        return G.text(prob, B.SWEEPS, B.T0, B.HOLD, B.GREEDY, seed, swaps=B.SWAPS)
    return G.text(prob, 0, 1, 0, 0, seed, state, swaps=B.SWAPS)


def binary(args, body, path):
    """One run; the report is kept at path and not repeated."""
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        t = time.time()
        r = subprocess.run(["nice", "-n", "10", str(BIN), "two", *map(str, args)], input=body.encode(), capture_output=True)
        if r.returncode:
            raise SystemExit(f"{path.name}: exit {r.returncode} {r.stderr.decode()[-500:]}")
        path.with_suffix(".log").write_text(r.stderr.decode() + f"seconds {time.time() - t:.0f}\n")
        path.with_suffix(".tmp").write_bytes(r.stdout)
        path.with_suffix(".tmp").rename(path)
        print(f"{path.name}: {time.time() - t:.0f} s", flush=True)
    return path.read_text()


def parse(report):
    said = dict(line.split(" ", 1) for line in report.splitlines())
    ints = lambda k: [int(x) for x in said[k].split()]
    return dict(joint=float(said["joint"]), choice=ints("choice"), key=ints("key"), key2=ints("key2") if "key2" in said else None,
                letters=said["letters"], one_joint=float(said.get("one_joint", "nan")), one_letters=said.get("one_letters"))


def hits(prob, choice, letters, marked):
    """T587's count with each token's own letter: (right, all) over the tokens of the true units in marked, and over all."""
    labels, truth = prob["labels"], iter(prob["truth"])
    at = hit = n = hit_m = n_m = 0
    for t, true in zip(prob["words"], prob["tw"]):
        word = prob["types"][t][choice[t]]
        same = [labels[u][1] for u in word] == [u[1] for u in true]
        for i, unit in enumerate(true):
            letter = next(truth).translate(NORM)
            ok = same and letters[at + i].translate(NORM) == letter
            hit, n = hit + ok, n + 1
            if unit in marked:
                hit_m, n_m = hit_m + ok, n_m + 1
        at += len(word)
    assert at == len(letters)
    return hit, n, hit_m, n_m


def row(prob, got, marked):
    hit, n, hit_m, n_m = hits(prob, got["choice"], got["letters"], marked)
    two = [i for i, c in enumerate(got["key2"] or []) if c >= 0]
    out = dict(joint=got["joint"], acc=hit / n, two_letter_units=len(two),
               two=[[list(prob["labels"][i]), prob["alphabet"][got["key"][i]] + prob["alphabet"][got["key2"][i]]] for i in two])
    if marked:
        out.update(acc_shared=hit_m / n_m, shared_tokens=n_m, two_shared=sum(prob["labels"][i] in marked for i in two))
    if got["key2"] is None:  # one letter per unit: must be T1801's count
        theirs = G.scored(prob, got)["acc"]
        assert abs(theirs - out["acc"]) < 1e-12, "the count differs from T1801's"
    if got["one_letters"]:
        hit, n, hit_m, n_m = hits(prob, got["choice"], got["one_letters"], marked)
        out.update(one_joint=got["one_joint"], one_acc=hit / n)
        if marked:
            out["one_acc_shared"] = hit_m / n_m
    return out


def recount(prob, got):
    """The two-letter joint computed apart from the binary."""
    lm = Q.Letters(prob["train"])
    al, alpha, units, q = prob["alphabet"], prob["alpha"], prob["units"], prob["q"]
    n_uc, n_rc, letters, at, prior = collections.Counter(), collections.Counter(), got["letters"], 0, []
    for t in prob["words"]:
        split = prob["types"][t][got["choice"][t]]
        if q is not None:
            prior.append(math.log(1 - q if len(split) == 1 else q))
        for u in split:
            c = al.index(letters[at])
            assert c in (got["key"][u], got["key2"][u]), "a token's letter is not one of its unit's"
            n_uc[u, c] += 1
            n_rc[units[u][0], c] += 1
            at += 1
    crp = [math.lgamma(alpha) - math.lgamma(alpha + n) for n in n_rc.values()]
    for (u, _), n in n_uc.items():
        length = units[u][1]
        base = alpha * prob["p_end"] * (1 - prob["p_end"]) ** (length - 1) / prob["glyphs"] ** length
        crp.append(math.lgamma(base + n) - math.lgamma(base))
    two = sum(c >= 0 for c in got["key2"])
    return lm.sequence(letters) + math.fsum(crp) + math.fsum(prior) - PENALTY * two


def schedule(t0=T0, sweeps=SWEEPS, hold=HOLD):
    return [PENALTY, t0, sweeps, hold, GREEDY]


def control(cs, probs, scratch, out):
    summary = json.loads((T1814 / "summary.json").read_text())["ciphers"]
    r = summary["a"]["modes"]["blind"]["result"]["restart"]
    off = stage1(probs["a_blind"], G.restart_seed("t1814-a-blind", 0, r))
    jobs = [("check1", ["off"], off)]
    for c, name in (("c", "positive"), ("a", "negative")):
        prob = probs[f"{c}_true"]
        jobs.append((name, schedule(), stage1(prob, G.restart_seed(f"t1818-{name}", 0, 0), G.reference(prob))))
    with ThreadPoolExecutor(WORKERS) as ex:
        reps = dict(ex.map(lambda j: (j[0], binary(j[1], j[2], scratch / "control" / f"{j[0]}.txt")), jobs))
    stored = (T1814 / "states" / "a_blind.txt").read_text()
    res = dict(check1=dict(restart=r, byte_identical=reps["check1"] == stored,
                           **row(probs["a_blind"], parse(reps["check1"]), set())))
    res["check1"]["passed"] = res["check1"]["byte_identical"]
    pos = parse(reps["positive"])
    res["positive"] = row(probs["c_true"], pos, cs["c"]["marked"])
    res["positive"]["passed"] = res["positive"]["acc_shared"] >= .80 and res["positive"]["acc"] >= .98
    res["negative"] = row(probs["a_true"], parse(reps["negative"]), set())
    res["negative"]["passed"] = res["negative"]["two_letter_units"] <= 2
    mine = recount(probs["c_true"], pos)
    res["recount"] = dict(binary=pos["joint"], python=mine, relative=abs(pos["joint"] - mine) / abs(mine))
    res["recount"]["passed"] = res["recount"]["relative"] <= 1e-6
    res["passed"] = all(res[k]["passed"] for k in ("check1", "positive", "negative", "recount"))
    (out / "control.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))
    return res["passed"]


def jobs_for(probs, seeds, names, per_seed):
    return [(f"{n}-s{s}r{r}", n, G.restart_seed(f"t1818-{n.replace('_', '-')}", s, r))
            for s in seeds for n in names for r in range(per_seed[n])]


def tune(cs, probs, scratch, out):
    """Stage 1 once per seed on (c) true, then each stage 2 schedule from that state; judged by joint only."""
    prob = probs["c_true"]
    base = jobs_for(probs, TUNE_SEEDS, ["c_true"], dict(c_true=1))
    with ThreadPoolExecutor(WORKERS) as ex:
        states = list(ex.map(lambda j: parse(binary(["off"], stage1(prob, j[2]), scratch / "tune" / f"{j[0]}-one.txt")), base))
        jobs = [(t, j, s) for t in TUNE for j, s in zip(base, states)]
        reps = list(ex.map(lambda x: parse(binary(schedule(*x[0]), stage1(prob, x[1][2], x[2]),
                                                  scratch / "tune" / f"{x[1][0]}-{'-'.join(map(str, x[0]))}.txt")), jobs))
    rows = [dict(t0=t[0], sweeps=t[1], hold=t[2], job=j[0], joint=g["joint"]) for (t, j, _), g in zip(jobs, reps)]
    (out / "tune.json").write_text(json.dumps(rows, indent=1) + "\n")
    print(json.dumps(rows, indent=1))
    return True


def main(cs, probs, scratch, out, k):
    jobs = jobs_for(probs, SEEDS, ["c_true", "a_blind", "c_blind"], PER_SEED)
    with ThreadPoolExecutor(WORKERS) as ex:
        list(ex.map(lambda j: binary(schedule(), stage1(probs[j[1]], j[2]), scratch / f"pass{k}" / f"{j[0]}.txt"), jobs))
    return True


def pct(x):
    return "-" if x is None else f"{x:.4f}".lstrip("0")


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]) + "\n"


def score(cs, probs, scratch, out):
    jobs = jobs_for(probs, SEEDS, ["c_true", "a_blind", "c_blind"], PER_SEED)
    rows, differ, missing = [], [], []
    for job, name, _ in jobs:
        first, second = scratch / "pass0" / f"{job}.txt", scratch / "pass1" / f"{job}.txt"
        if not first.exists() or not second.exists():
            missing.append(job)
            continue
        if first.read_bytes() != second.read_bytes():
            differ.append(job)
        marked = cs["c"]["marked"] if name.startswith("c") else set()
        seed, restart = map(int, job.split("-s")[1].split("r"))
        rows.append(dict(problem=name, seed=seed, restart=restart, **row(probs[name], parse(first.read_text()), marked)))
    (out / "states").mkdir(exist_ok=True)
    res = dict(jobs=len(jobs), identical=len(jobs) - len(differ) - len(missing), differ=differ, missing=missing, problems={})
    for name in PER_SEED:
        mine = [r for r in rows if r["problem"] == name]
        if len(mine) != 3 * PER_SEED[name]:
            continue
        best = max(mine, key=lambda r: r["joint"])
        report = (scratch / "pass0" / f"{name}-s{best['seed']}r{best['restart']}.txt").read_text()
        (out / "states" / f"{name}.txt").write_text(report)
        got = parse(report)
        mine_joint = recount(probs[name], got)
        res["problems"][name] = dict(result=best, recount_relative=abs(got["joint"] - mine_joint) / abs(mine_joint),
                                     restarts=len(mine), restarts_reading=sum(r["acc"] >= .5 for r in mine),
                                     per_seed={s: max((r for r in mine if r["seed"] == s), key=lambda r: r["joint"]) for s in SEEDS})
    control_ok = json.loads((out / "control.json").read_text())["passed"]
    two, blind = res["problems"].get("c_true"), res["problems"].get("a_blind")
    if two and blind:
        t, b = two["result"], blind["result"]
        res["check2"] = dict(shared=t["acc_shared"], all=t["acc"], passed=t["acc_shared"] > .5328 and t["acc"] >= .945)
        res["check3"] = dict(two_letter_units=b["two_letter_units"], acc=b["acc"], passed=b["two_letter_units"] <= 2 and b["acc"] >= .99)
    if not control_ok:
        res["verdict"] = "control-failed"
    elif "check2" not in res or differ:
        res["verdict"] = "undecided"
    elif not res["check2"]["passed"]:
        res["verdict"] = "refuted"
    else:
        res["verdict"] = "supported" if res["check3"]["passed"] else "mixed"
    (out / "restarts.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (out / "summary.json").write_text(json.dumps(res, indent=1) + "\n")
    text = "## Results, highest joint over seeds 7 to 9\n\n"
    text += table(["problem", "seed", "restart", "letters", "shared", "two-letter units", "restarts >= .5", "stage 1 letters", "stage 1 shared", "joint"],
                  [[n, m["result"]["seed"], m["result"]["restart"], pct(m["result"]["acc"]), pct(m["result"].get("acc_shared")),
                    m["result"]["two_letter_units"], f'{m["restarts_reading"]} of {m["restarts"]}', pct(m["result"].get("one_acc")),
                    pct(m["result"].get("one_acc_shared")), f'{m["result"]["joint"]:,.1f}'] for n, m in res["problems"].items()])
    text += "\n## Each seed's own best\n\n"
    text += table(["problem", "seed", "letters", "shared", "two-letter units", "joint"],
                  [[n, s, pct(r["acc"]), pct(r.get("acc_shared")), r["two_letter_units"], f'{r["joint"]:,.1f}']
                   for n, m in res["problems"].items() for s, r in m["per_seed"].items()])
    (out / "tables.md").write_text(text)
    print(json.dumps({k: res[k] for k in ("jobs", "identical", "differ", "missing", "verdict")}))
    print(text)
    return True


if __name__ == "__main__":
    repo, bib, dl, scratch, out = (Path(a).resolve() for a in sys.argv[1:6])
    phase = sys.argv[6]
    out.mkdir(parents=True, exist_ok=True)
    ctx, cs, probs = setup(repo, bib, dl, scratch, out)
    if phase == "hash":
        ok = True  # setup compared every problem file
        print("problem files match T1814's")
    elif phase == "main":
        ok = main(cs, probs, scratch, out, int(sys.argv[7]))
    else:
        ok = dict(control=control, tune=tune, score=score)[phase](cs, probs, scratch, out)
    sys.exit(0 if ok else 3)
