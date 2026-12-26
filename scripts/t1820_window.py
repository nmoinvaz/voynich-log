"""T1820: the targeted decode window as a job list and a scorer. Plan: results/t1820/plan.md. Builds; runs nothing at scale.

Usage: t1820_window.py PHASE [options]   (python3.14 -B -s; DL is ~/Source/voynich-log/dl, DATA is DL/t1820_window)
  controls   the planted control problems        (needs PYTHONHASHSEED=0 and --repo, voynich-research)
  texts      the manuscript and decoy problems   (needs --timm, the long Timm text)
  jobs       jobs.csv, reserved.csv and problems.sha256 under --results, from DATA/problems
  dry        one job of each kind on development text, DATA/dry, and dry.csv under --results
  run        every job of one --shard of --results/jobs.csv, DATA/runs
Problem files and reports hold Bible and manuscript words, so DATA stays out of git."""
import argparse, csv, hashlib, json, math, random, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1820_text as X  # noqa: E402
import t1820_score as S  # noqa: E402
import t1811_gibbs as B  # noqa: E402
import t1806_bench as N  # noqa: E402
import t1806_score as A  # noqa: E402

G = B.G
KEYS = ("one", "two")
SWEEPS, T0, HOLD, GREEDY, SWAPS, SEED = 1000, 5, G.HOLD, G.GREEDY, G.SWAPS, 3
STAGE2 = (100, 3, 100, 100, 50)
DRY = dict(sweeps=50, hold=10, greedy=10, stage2=(100, 3, 50, 10, 10), restarts=2)
RESTARTS = dict(manuscript=24, control=24, shuffle=8, timm=8)
RATE = dict(one=284 / 23000, two=1.25 * 284 / 23000)  # CPU seconds per word per restart
SHARD_S = 8 * 3600
TUNE = HERE.parent / "results/t587/t580_B_units.jsonl"
WORKERS = 2


# problem files

def write(out, name, lines, train, truth=None, sweeps=SWEEPS, hold=HOLD, greedy=GREEDY):
    """A gibbs problem (seed 0), its cipher words by line, and a control's true units."""
    words = [w for ln in lines for w in ln]
    prob, ok = B.build(words, train)
    assert all(ok), f"{name}: an unreadable word"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{name}.txt").write_text(G.text(prob, sweeps, T0, hold, greedy, 0, swaps=SWAPS), encoding="utf-8")
    (out / f"{name}.lines.json").write_text(json.dumps(lines, separators=(",", ":")) + "\n")
    if truth is not None:
        (out / f"{name}.truth.jsonl").write_text(N.dump(truth), encoding="utf-8")


def relabel(bibles, model):
    """Native letter -> Latin letter, matched by frequency rank over the two whole Bibles."""
    def rank(m):
        count = {}
        for w in X.bible(str(bibles), m)[0]:
            for c in w:
                count[c] = count.get(c, 0) + 1
        return sorted(count, key=lambda c: (-count[c], c))
    if X.BIBLE[model] not in ("Greek", "Hebrew", "Coptic-NT"):
        return {}
    native, latin = rank(model), rank("latin")
    assert len(native) <= len(latin)
    return dict(zip(native, latin))


def cipher(T, bibles, model):
    """The model's control cipher: lines of words of [role, glyphs, native letter]."""
    to = relabel(bibles, model)
    raw = "".join(X.passage(str(bibles), model)).translate(str.maketrans(to))
    _, _, rec = N.make(T, raw, 1820 + X.MODELS.index(model))
    back = {v: k for k, v in to.items()}
    return [[[[u[0], u[1], back.get(u[2], u[2])] for u in w] for w in ln] for ln in rec]


def glyph_lines(rec):
    return [[tuple(X.D.GLYPH.findall("".join(u[1] for u in w))) for w in ln] for ln in rec]


def noisy(rec, name, rates):
    words, _ = N.noisy([["".join(u[1] for u in w) for w in ln] for ln in rec], name, rates)
    return [[tuple(X.D.GLYPH.findall(w)) for w in ln] for ln in words]


def control_problems(T, a, out, model, sizes, **schedule):
    rec = cipher(T, a.bibles, model)
    train, rates = X.letter_text(str(a.bibles), a.dl, model), N.rates(a.dl)
    for part, n in sizes.items():
        short = X.cut(rec, n)
        assert sum(map(len, short)) == n, f"{model}: the control cipher is shorter than part {part}"
        name = f"{model}-control-{part}"
        truth = [[[[u[1], u[2]] for u in w] for w in ln] for ln in short]
        write(out, name, glyph_lines(short), train, truth, **schedule)
        write(out, f"{name}-noisy", noisy(short, name, rates), train, truth, **schedule)
        print(name, n, flush=True)


def sizes(a):
    held = set(X.reserved(a.dl))
    return {p: sum(map(len, X.manuscript(a.dl, p, held)[0])) for p in X.PARTS}


def shuffled(lines, text, part):
    rnd = random.Random(f"1820-shuffle-{text}-{part}")
    out = [list(ln) for ln in lines]
    for ln in out:
        rnd.shuffle(ln)
    return out


def timm_lines(path, text, n):
    lines = X.timm(path)
    out = X.cut(X.transform(lines, [False] * len(lines), text), n)
    assert sum(map(len, out)) == n, "the Timm text is too short"
    return out


def controls(a):
    T = N.generator(a.repo, a.bibles, a.dl, a.data / "work")
    n = sizes(a)
    for model in a.models:
        control_problems(T, a, a.data / "problems", model, n)


def texts(a):
    held = set(X.reserved(a.dl))
    out = a.data / "problems"
    for model in a.models:
        train = X.letter_text(str(a.bibles), a.dl, model)
        for part in X.PARTS:
            lines, firsts, _ = X.manuscript(a.dl, part, held)
            n = sum(map(len, lines))
            for text in X.TEXTS:
                cell = X.transform(lines, firsts, text)
                name = f"{model}-{text}-{part}"
                write(out, name, cell, train)
                write(out, f"{name}-shuffle", shuffled(cell, text, part), train)
                write(out, f"{name}-timm", timm_lines(a.timm, text, n), train)
        print(model, flush=True)


# the job list

def listing():
    """(run id, kind, model, text, key, part, noisy, problem) of every job."""
    for m in X.MODELS:
        for key in KEYS:
            for part in X.PARTS:
                for text in X.TEXTS:
                    cell = f"{m}-{text}-{part}"
                    for kind, problem in (("manuscript", cell), ("shuffle", f"{cell}-shuffle"), ("timm", f"{cell}-timm")):
                        yield f"{kind}-{m}-{text}-{key}-{part}", kind, m, text, key, part, "", problem
                for noise in ("", "-noisy"):
                    yield f"control-{m}-{key}-{part}{noise}", "control", m, "", key, part, int(bool(noise)), f"{m}-control-{part}{noise}"


def shard(rows):
    n = math.ceil(sum(r["cpu_s_estimate"] for r in rows) / SHARD_S)
    load = [0.0] * n
    for r in sorted(rows, key=lambda r: (-r["cpu_s_estimate"], r["run_id"])):
        at = min(range(n), key=lambda i: (load[i], i))
        load[at] += r["cpu_s_estimate"]
        r["shard"] = at + 1
    return load


def table(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def jobs(a):
    probs, rows = a.data / "problems", []
    for run_id, kind, model, text, key, part, noise, problem in listing():
        lines = json.loads((probs / f"{problem}.lines.json").read_text())
        words = sum(map(len, lines))
        rows.append(dict(run_id=run_id, kind=kind, model=model, text=text, key=key, part=part, noisy=noise, seed=SEED,
                         restarts=RESTARTS[kind], problem=problem, words=words,
                         cpu_s_estimate=round(RESTARTS[kind] * words * RATE[key], 1), shard=0))
    load = shard(rows)
    a.results.mkdir(parents=True, exist_ok=True)
    table(a.results / "jobs.csv", rows)
    held = X.reserved(a.dl)
    left = {p: X.manuscript(a.dl, p, set(held))[2] for p in X.PARTS}
    table(a.results / "reserved.csv", [dict(folio=f"f{f}", words_A=left["A"][f], words_B=left["B"][f]) for f in held])
    names = sorted(p.name for p in probs.iterdir())
    (a.results / "problems.sha256").write_text("".join(f"{hashlib.sha256((probs / n).read_bytes()).hexdigest()}  {n}\n" for n in names))
    kinds = {k: sum(r["kind"] == k for r in rows) for k in RESTARTS}
    print(json.dumps(dict(jobs=len(rows), kinds=kinds, restarts=sum(r["restarts"] for r in rows), shards=len(load),
                          cpu_hours=round(sum(load) / 3600, 1), largest_shard_hours=round(max(load) / 3600, 2))))


# running and scoring

def solve(a, body, name, key, restarts, stage2):
    """Every restart of one job; returns the report with the highest joint, each restart's joint and the seconds."""
    head, tail = body.split("\nS\n")
    sweeps, t0, hold, greedy, _, rest = tail.split("\n", 5)  # the S section is one value a line, the seed last
    args = [str(a.gibbs1), "solve"] if key == "one" else [str(a.gibbs2), "two", *map(str, stage2)]

    def one(r):
        seeded = "\n".join((head, "S", sweeps, t0, hold, greedy, str(G.restart_seed(name, SEED, r)), rest))
        t = time.time()
        got = subprocess.run(args, input=seeded.encode(), capture_output=True)
        if got.returncode:
            raise SystemExit(f"{name}: exit {got.returncode} {got.stderr.decode()[-400:]}")
        report = got.stdout.decode()
        joint = float(dict(ln.split(" ", 1) for ln in report.splitlines())["joint"])
        return joint, report, time.time() - t

    with ThreadPoolExecutor(WORKERS) as ex:
        runs = list(ex.map(one, range(restarts)))
    best = max(range(restarts), key=lambda i: runs[i][0])
    return runs[best][1], [r[0] for r in runs], sum(r[2] for r in runs)


def section(rows, name):
    at = rows.index(name)
    return rows[at + 2:at + 2 + int(rows[at + 1])]


def reading(body, lines, report):
    """The report's letters, and by cipher line its (glyphs, letter) units."""
    rows = body.split("\n")
    units = [int(r.split()[1]) for r in section(rows, "U")]
    types = []
    for row in section(rows, "Y"):
        v, at, splits = [int(x) for x in row.split()], 1, []
        for _ in range(v[0]):
            splits.append(v[at + 1:at + 1 + v[at]])
            at += 1 + v[at]
        types.append(splits)
    words = iter(int(x) for x in rows[rows.index("W") + 2].split())
    said = dict(ln.split(" ", 1) for ln in report.splitlines())
    choice, letters = [int(x) for x in said["choice"].split()], said["letters"]
    at, spans = 0, []
    for ln in lines:
        line = []
        for w in ln:
            t = next(words)
            cursor = 0
            for u in types[t][choice[t]]:
                line.append(["".join(w[cursor:cursor + units[u]]), letters[at]])
                cursor, at = cursor + units[u], at + 1
            assert cursor == len(w), "a split does not cover its word"
        spans.append(line)
    assert at == len(letters)
    return letters, spans, float(said["joint"])


def scored(scorer, probs, name, report):
    body = (probs / f"{name}.txt").read_text(encoding="utf-8")
    lines = json.loads((probs / f"{name}.lines.json").read_text())
    letters, spans, joint = reading(body, lines, report)
    units = len(letters)
    row = dict(words=sum(map(len, lines)), units=units, joint=joint, joint_per_unit=round(joint / units, 6), **scorer.share(letters))
    truth = probs / f"{name}.truth.jsonl"
    if truth.exists():
        row["accuracy"] = A.score([json.loads(x) for x in truth.read_text(encoding="utf-8").splitlines()], spans)["acc"]
    return row


def job(a, scorer, probs, out, run_id, name, key, restarts, stage2):
    body = (probs / f"{name}.txt").read_text(encoding="utf-8")
    report, joints, seconds = solve(a, body, name, key, restarts, stage2)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{run_id}.report").write_text(report, encoding="utf-8")
    row = scored(scorer, probs, name, report)
    print(f"{run_id}: {seconds:.0f} process seconds", file=sys.stderr, flush=True)
    return dict(row, joints=joints)


def stand_in(n):
    """The T580 tune cipher as manuscript lines of n words, and its true units."""
    rec = X.cut([json.loads(x) for x in TUNE.read_text().splitlines()], n)
    assert sum(map(len, rec)) == n, "the tune cipher is shorter than part B"
    return glyph_lines(rec), rec


def dry(a):
    out = a.data / "dry"
    probs, model = out / "problems", "latin"
    n = sizes(a)["B"]
    schedule = {k: DRY[k] for k in ("sweeps", "hold", "greedy")}
    T = N.generator(a.repo, a.bibles, a.dl, a.data / "work")
    control_problems(T, a, probs, model, {"B": n}, **schedule)
    train = X.letter_text(str(a.bibles), a.dl, model)
    lines, _ = stand_in(n)
    listed = []
    for key, text in (("one", "kt"), ("two", "mr")):
        cell = X.transform(lines, [False] * len(lines), text)
        name = f"tune-{text}-B"
        write(probs, name, cell, train, **schedule)
        write(probs, f"{name}-shuffle", shuffled(cell, text, "B"), train, **schedule)
        write(probs, f"{name}-timm", timm_lines(a.timm, text, n), train, **schedule)
        listed += [("manuscript", key, name), ("control", key, f"{model}-control-B"), ("control-noisy", key, f"{model}-control-B-noisy"),
                   ("shuffle", key, f"{name}-shuffle"), ("timm", key, f"{name}-timm")]
    scorer = S.scorer_for(model, str(a.bibles), a.dl)
    rows = []
    for kind, key, name in listed:
        got = job(a, scorer, probs, out, f"{kind}-{key}", name, key, DRY["restarts"], DRY["stage2"])
        got.pop("joints")
        rows.append(dict(kind=kind, key=key, problem=name, restarts=DRY["restarts"], sweeps=DRY["sweeps"],
                         **dict(dict(accuracy=""), **got)))
    a.results.mkdir(parents=True, exist_ok=True)
    table(a.results / "dry.csv", rows)


def run(a):
    with open(a.results / "jobs.csv", encoding="utf-8", newline="") as f:
        todo = [r for r in csv.DictReader(f) if int(r["shard"]) == a.shard]
    assert todo, "no job in this shard"
    scorers = {}
    for r in todo:
        done = a.data / "runs" / f"{r['run_id']}.json"
        if done.exists():
            continue
        if r["model"] not in scorers:
            scorers[r["model"]] = S.scorer_for(r["model"], str(a.bibles), a.dl)
        got = job(a, scorers[r["model"]], a.data / "problems", done.parent, r["run_id"], r["problem"], r["key"], int(r["restarts"]), STAGE2)
        done.write_text(json.dumps(dict(r, **got)) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=("controls", "texts", "jobs", "dry", "run"))
    ap.add_argument("--repo", type=Path)
    ap.add_argument("--bibles", type=Path)
    ap.add_argument("--dl", type=Path, required=True)
    ap.add_argument("--data", type=Path, help="default DL/t1820_window")
    ap.add_argument("--results", type=Path, default=HERE.parent / "results/t1820")
    ap.add_argument("--timm", type=Path, help="default DATA/timm/long/generate/generated_text.txt")
    ap.add_argument("--gibbs1", type=Path)
    ap.add_argument("--gibbs2", type=Path)
    ap.add_argument("--shard", type=int)
    ap.add_argument("--models", nargs="+", default=list(X.MODELS))
    a = ap.parse_args()
    a.dl = a.dl.resolve()
    a.bibles = (a.bibles or a.dl / "bible").resolve()
    a.data = (a.data or a.dl / "t1820_window").resolve()
    a.timm = a.timm or a.data / "timm/long/generate/generated_text.txt"
    dict(controls=controls, texts=texts, jobs=jobs, dry=dry, run=run)[a.phase](a)
