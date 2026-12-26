"""T1815: does the Gibbs decipherer's blind read hold on other ciphers from the same generator? Plan: results/t1815/plan.md.
No manuscript text is read for decoding and no benchmark target is run.
Usage: PYTHONHASHSEED=0 python3.14 -B -s t1815_run.py REPO BIBLES SCRATCH DL OUTDIR WORKERS PHASE [K]
Phases: control1, gen (all six; gen1 K is one), control2, control3, score, problems, hashseeds, summary."""
import collections, hashlib, json, os, random, subprocess, sys, threading, time, types
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
RES = HERE.parent / "results"
SEEDS = tuple(range(901, 907))
START = (200002, 630008, 1060001, 1490001, 1920000, 2350000)
SOLVER_SEEDS, PER = (3, 4, 5, 6, 7, 8), 4
READ, NEG, FRESH, SEARCH = .80, .30, .02, .5
TUNE = RES / "t587" / "t580_B_units.jsonl"
REPO, BIB, SCRATCH, DL, OD, WORKERS = (None,) * 6


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def patch_manuscript_path():
    """T459 names the transcription by a macOS path; the generator reads only its page headers."""
    argv, sys.argv = sys.argv, sys.argv[:1] + ["."] * 8
    import t459_hands as H
    sys.argv = argv
    H.ZL = REPO / "voynich_20261028/data/ZL3b-n.txt"
    H.page_info.__defaults__ = (H.ZL,)


def generator(name):
    patch_manuscript_path()
    import t1806_bench as B
    return B, B.generator(REPO, BIB, DL, SCRATCH / "work" / name)


def bible_text(T):
    """Every word of the Latin Bible and its letters as the generator cuts them."""
    import t227_228 as BB
    words = BB.bible_u(BIB, "Latin")
    return words, T.Q.cipher_letters(words)


def window_starts(words, full):
    """The first word start at or after letter 200,000 + 430,000 k."""
    at, starts = 0, []
    for w in words:
        starts.append(at)
        at += len(w)
    assert at == len(full)
    out = []
    for k in range(6):
        want = 200000 + 430000 * k
        out.append(next(s for s in starts if s >= want))
    assert tuple(out) == START, out
    return out


def lm_texts(full):
    """The standard letter model's text and T1815's: the tail less the six windows."""
    from t346_decode import bible_letters
    tail = bible_letters(BIB, "Latin", "tail")
    head = len(bible_letters(BIB, "Latin", "head"))
    norm = str.maketrans("jv", "iu")
    assert full[head:].translate(norm) == tail.translate(norm)
    parts, at = [], head
    for s in START:
        parts.append(full[at:s])
        at = s + 56000
    parts.append(full[at:])
    return tail, "".join(parts)


def window_share(window, train, n=40):
    keys = {train[i:i + n] for i in range(len(train) - n + 1)}
    return sum(window[i:i + n] in keys for i in range(len(window) - n + 1)) / (len(window) - n + 1)


def control1():
    B, T = generator("control1")
    _, full = bible_text(T)
    X, _, rec = B.make(T, full[:B.LETTERS], 900)
    lines, stored = T.F.dump(X), RES / "t580/B_seed900.lines.jsonl"
    units, stored_units = B.dump(rec), TUNE.read_text()
    row = dict(lines_sha256=sha(lines), stored_lines_sha256=B.sha(stored), lines_identical=lines == stored.read_text(),
               units_sha256=sha(units), stored_units_sha256=B.sha(TUNE), units_identical=units == stored_units)
    row["passed"] = row["lines_identical"] and row["units_identical"]
    (OD / "control1.json").write_text(json.dumps(row, indent=1) + "\n")
    print(json.dumps(row), flush=True)
    return row["passed"]


def gen1(k):
    seed = SEEDS[k]
    B, T = generator(f"c{seed}")
    words, full = bible_text(T)
    window_starts(words, full)
    raw = full[START[k]:START[k] + B.LETTERS]
    X, truth, rec = B.make(T, raw, seed)
    E, job = T.G.E, ("t572", 3, "B", .05, seed)
    ds = E.M.desks("revise", "B", E.RATE, seed)[0]
    checks = dict(recovered=E.read(X, truth, job, ds), bar=E.BAR, **E.checks(job, ds))
    sound = checks["recovered"] >= E.BAR and not (checks["shared"] or checks["edges_changed"] or checks["over_cap"])
    lines = B.cut(rec)
    plain = "".join(u[2] for ln in lines for w in ln for u in w)
    assert raw.startswith(plain)
    _, train = lm_texts(full)
    share = window_share(raw, train)
    path = SCRATCH / "cipher" / f"c{seed}.units.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(B.dump(lines))
    row = dict(seed=seed, window_start=START[k], words=sum(map(len, lines)), lines=len(lines), units=sum(len(w) for ln in lines for w in ln),
               letters=len(plain), plain_sha256=sha(plain), units_sha256=B.sha(path), **checks, sound=sound, window_share=share,
               fresh=share < FRESH)
    (SCRATCH / "cipher" / f"c{seed}.gen.json").write_text(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)
    return True


def gen():
    """One process per cipher, as T1806 ran them."""
    def one(k):
        env = dict(os.environ, PYTHONHASHSEED="0")
        r = subprocess.run([sys.executable, "-B", "-s", __file__, *sys.argv[1:7], "gen1", str(k)], env=env, capture_output=True, text=True)
        print(f"gen1 {k}: exit {r.returncode}", file=sys.stderr, flush=True)
        if r.returncode:
            print(r.stderr[-3000:], file=sys.stderr)
        return r.returncode
    with ThreadPoolExecutor(WORKERS) as ex:
        codes = list(ex.map(one, range(6)))
    rows = [json.loads((SCRATCH / "cipher" / f"c{s}.gen.json").read_text()) for s in SEEDS]
    (OD / "gen.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return not any(codes)


G = A = Q = None


class Shim:
    """Stands in for G's subprocess module so that every binary run reports its CPU seconds."""
    local = threading.local()

    @staticmethod
    def run(cmd, input, capture_output, check):
        with open(SCRATCH / f"bin-{threading.get_ident()}.in", "w+b") as fi, open(SCRATCH / f"bin-{threading.get_ident()}.out", "w+b") as fo:
            fi.write(input)
            fi.flush()
            fi.seek(0)
            t = time.monotonic()
            p = subprocess.Popen(cmd, stdin=fi, stdout=fo, stderr=subprocess.DEVNULL)
            _, status, ru = os.wait4(p.pid, 0)
            p.returncode = os.waitstatus_to_exitcode(status)
            if p.returncode:
                raise subprocess.CalledProcessError(p.returncode, cmd)
            fo.seek(0)
            out = fo.read()
        Shim.local.cost = (ru.ru_utime + ru.ru_stime, time.monotonic() - t)
        return types.SimpleNamespace(stdout=out)


def load_solver():
    global G, A, Q
    sys.argv = sys.argv[:1] + ["."] * 8
    import mx
    import t1801_run as G_
    import t587_adapter as A_
    import t1801_score as Q_
    G, A, Q = G_, A_, Q_
    mx.setup(str(REPO), str(DL))
    G.subprocess = Shim
    chosen = json.loads((RES / "t1801" / "dev.json").read_text())["chosen"]
    assert (chosen["t0"], chosen["sweeps"]) == (5, 1000), chosen


def context(path, train):
    tpages, truth = A.convert(A.read(path))
    tw = [w for pg in tpages for w in pg]
    return types.SimpleNamespace(alphabet="".join(sorted(set(train))), train=train, tw=tw, truth=truth, gwords=G.P.glyph_words(tpages))


def shuffled(ctx):
    rnd = random.Random("1815-shuffle")
    order = list(range(len(ctx.tw)))
    rnd.shuffle(order)
    it = iter(ctx.truth)
    per = [[next(it) for _ in w] for w in ctx.tw]
    return types.SimpleNamespace(alphabet=ctx.alphabet, train=ctx.train, tw=[ctx.tw[i] for i in order],
                                 gwords=[ctx.gwords[i] for i in order], truth=[c for i in order for c in per[i]])


def restarts(jobs, tag):
    """jobs: (label, prob, name, solver seed, restart). Returns the binary's result, CPU and wall seconds for each, in order."""
    def one(job):
        label, prob, name, seed, r = job
        got = G.binary("solve", G.text(prob, 1000, 5, G.HOLD, G.GREEDY, G.restart_seed(name, seed, r), swaps=G.SWAPS))
        cpu, wall = Shim.local.cost
        print(f"  {label} seed {seed} restart {r}: joint {got['joint']:.1f} {wall:.0f}s", file=sys.stderr, flush=True)
        return got, cpu, wall
    with ThreadPoolExecutor(WORKERS) as ex:
        return list(ex.map(one, jobs))


def rows_of(label, prob, jobs, out):
    rows = []
    for (_, _, _, seed, r), (got, _, _) in zip(jobs, out):
        rows.append(dict(cipher=label, seed=seed, restart=r, joint=got["joint"], lm=got["lm"], crp=got["crp"], prior=got["prior"],
                         best_sweep=got["best_sweep"], greedy_sweeps=got["greedy_sweeps"], units_in_use=sum(c >= 0 for c in got["key"]),
                         **G.scored(prob, got)))
    best = max(range(len(rows)), key=lambda i: rows[i]["joint"])
    for i, r in enumerate(rows):
        r["kept"] = i == best
    return rows, best


def timing(label, jobs, out):
    with open(OD / "timing.jsonl", "a") as f:
        for (_, _, _, seed, r), (_, cpu, wall) in zip(jobs, out):
            f.write(json.dumps(dict(cipher=label, seed=seed, restart=r, cpu_s=round(cpu, 2), wall_s=round(wall, 2))) + "\n")


def jobs_for(label, prob, name, seeds):
    return [(label, prob, name, s, r) for s in seeds for r in range(PER)]


def save_state(name, got):
    (OD / "states").mkdir(exist_ok=True)
    (OD / "states" / f"{name}.txt").write_text(got["report"])


def check_joint(prob, got, lm=None):
    lm = lm or Q.Letters(prob["train"])
    mine, letters = Q.joint(prob, lm, got["choice"], got["key"])
    return dict(reported=got["joint"], python=mine, relative=abs(got["joint"] - mine) / abs(mine), letters_equal=letters == got["letters"])


def control2():
    load_solver()
    train = G.L.bible_letters(BIB, "Latin", "tail")
    prob = G.blind_problem(context(TUNE, train))
    jobs = jobs_for("tune", prob, "blind", SOLVER_SEEDS)
    out = restarts(jobs, "control2")
    rows, best = rows_of("tune", prob, jobs, out)
    timing("control2", jobs, out)
    save_state("control2", out[best][0])
    (OD / "control2.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    old = {(r["seed"], r["restart"]): r for r in map(json.loads, (RES / "t1801/round2/blind.jsonl").read_text().splitlines())}
    diffs = [abs(r["joint"] - old[r["seed"], r["restart"]]["joint"]) / abs(r["joint"]) for r in rows if (r["seed"], r["restart"]) in old]
    res = dict(kept=rows[best], bar=READ, passed=rows[best]["acc"] >= READ, round2_restarts_compared=len(diffs),
               round2_largest_relative_joint_difference=max(diffs), round2_reproduced=max(diffs) <= 1e-9,
               reading_share=sum(r["acc"] >= SEARCH for r in rows) / len(rows), joint_check=check_joint(prob, out[best][0]))
    (OD / "control2.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res), flush=True)
    return res["passed"]


def control3():
    load_solver()
    train = G.L.bible_letters(BIB, "Latin", "tail")
    prob = G.blind_problem(shuffled(context(TUNE, train)))
    jobs = jobs_for("shuffled", prob, "blind-shuffled", SOLVER_SEEDS[:3])
    out = restarts(jobs, "control3")
    rows, best = rows_of("shuffled", prob, jobs, out)
    timing("control3", jobs, out)
    save_state("control3", out[best][0])
    (OD / "control3.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    res = dict(kept=rows[best], bar=NEG, passed=rows[best]["acc"] < NEG, best_acc_of_any_restart=max(r["acc"] for r in rows),
               joint_check=check_joint(prob, out[best][0]))
    (OD / "control3.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res), flush=True)
    return res["passed"]


def cipher_problems():
    load_solver()
    from t346_decode import bible_letters
    head = len(bible_letters(BIB, "Latin", "head"))
    tail = bible_letters(BIB, "Latin", "tail")
    parts, at = [], 0
    for s in START:
        parts.append(tail[at:s - head])
        at = s - head + 56000
    parts.append(tail[at:])
    train = "".join(parts)
    assert len(train) == len(tail) - 6 * 56000
    gen_rows = {r["seed"]: r for r in map(json.loads, (OD / "gen.jsonl").read_text().splitlines())}
    probs = {}
    for seed in SEEDS:
        path = SCRATCH / "cipher" / f"c{seed}.units.jsonl"
        assert sha(path.read_bytes()) == gen_rows[seed]["units_sha256"], f"cipher {seed} differs from gen.jsonl"
        probs[seed] = G.blind_problem(context(path, train))
    return probs, gen_rows


def score():
    probs, gen_rows = cipher_problems()
    live = [s for s in SEEDS if gen_rows[s]["sound"] and gen_rows[s]["fresh"]]
    print(f"sound and fresh ciphers: {live}", file=sys.stderr, flush=True)
    jobs = [j for s in live for j in jobs_for(f"c{s}", probs[s], f"t1815-{s}", SOLVER_SEEDS)]
    out = restarts(jobs, "score")
    all_rows, checks, lm = [], {}, Q.Letters(probs[live[0]]["train"])
    for s in live:
        mine = [(j, o) for j, o in zip(jobs, out) if j[0] == f"c{s}"]
        sub_jobs, sub_out = [m[0] for m in mine], [m[1] for m in mine]
        rows, best = rows_of(f"c{s}", probs[s], sub_jobs, sub_out)
        timing(f"c{s}", sub_jobs, sub_out)
        save_state(f"c{s}", sub_out[best][0])
        checks[f"c{s}"] = check_joint(probs[s], sub_out[best][0], lm)
        all_rows += rows
    (OD / "scored.jsonl").write_text("".join(json.dumps(r) + "\n" for r in all_rows))
    c2, c3 = (json.loads((OD / f"control{i}.json").read_text())["joint_check"] for i in (2, 3))
    checks.update(control2=c2, control3=c3)
    res = dict(bar=1e-6, largest_relative=max(c["relative"] for c in checks.values()), rows=checks,
               passed=all(c["relative"] <= 1e-6 and c["letters_equal"] for c in checks.values()))
    (OD / "joints.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(dict(passed=res["passed"], largest_relative=res["largest_relative"])), flush=True)
    return res["passed"]


def problems():
    """The solver's input text for every problem, hashed; the hashseeds phase runs this under each PYTHONHASHSEED."""
    probs, _ = cipher_problems()
    train = G.L.bible_letters(BIB, "Latin", "tail")
    ctx = context(TUNE, train)
    probs["tune"], probs["shuffled"] = G.blind_problem(ctx), G.blind_problem(shuffled(ctx))
    print(json.dumps({str(k): sha(G.text(p, 0, 1, 0, 0, 0)) for k, p in probs.items()}), flush=True)
    return True


def hashseeds():
    out = {}
    for k in range(5):
        env = dict(os.environ, PYTHONHASHSEED=str(k))
        r = subprocess.run([sys.executable, "-B", "-s", __file__, *sys.argv[1:7], "problems"], env=env, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-2000:]
        out[k] = json.loads(r.stdout.splitlines()[-1])
    same = all(out[k] == out[0] for k in out)
    (OD / "hashseeds.json").write_text(json.dumps(dict(identical=same, by_hashseed=out), indent=1) + "\n")
    print(json.dumps(dict(identical=same)), flush=True)
    return same


def summary():
    gen_rows = [json.loads(x) for x in (OD / "gen.jsonl").read_text().splitlines()]
    rows = [json.loads(x) for x in (OD / "scored.jsonl").read_text().splitlines()]
    joints = json.loads((OD / "joints.json").read_text())
    per, counted = {}, 0
    for g in gen_rows:
        c = f"c{g['seed']}"
        mine = [r for r in rows if r["cipher"] == c]
        if not mine:
            per[c] = dict(seed=g["seed"], sound=g["sound"], fresh=g["fresh"], counted=False)
            continue
        kept = next(r for r in mine if r["kept"])
        reading = [r for r in mine if r["acc"] >= SEARCH]
        read = kept["acc"] >= READ
        why = "read" if read else "selection miss" if reading else "search miss"
        per[c] = dict(seed=g["seed"], sound=g["sound"], fresh=g["fresh"], counted=True, restarts=len(mine), kept_seed=kept["seed"],
                      kept_restart=kept["restart"], kept_joint=kept["joint"], kept_acc=kept["acc"], kept_split_match=kept["split_match"],
                      reading_restarts=len(reading), reading_share=len(reading) / len(mine), read=read, outcome=why,
                      best_acc=max(r["acc"] for r in mine))
        counted += 1
    n = counted
    reads = sum(p.get("read", False) for p in per.values())
    verdict = ("undecided" if n < 5 else "supported" if reads * 6 >= 5 * n else "refuted" if reads * 3 <= n else "mixed")
    controls = {i: json.loads((OD / f"control{i}.json").read_text()) for i in (1, 2, 3)}
    res = dict(sound_ciphers=n, read=reads, verdict=verdict, joint_check_passed=joints["passed"],
               controls={i: c["passed"] for i, c in controls.items()}, per_cipher=per)
    (OD / "summary.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(dict(verdict=verdict, read=reads, of=n)), flush=True)
    return True


PHASES = dict(control1=control1, gen=gen, gen1=lambda: gen1(int(sys.argv[8])), control2=control2, control3=control3, score=score,
              problems=problems, hashseeds=hashseeds, summary=summary)

if __name__ == "__main__":
    REPO, BIB, SCRATCH, DL, OD = (Path(a).resolve() for a in sys.argv[1:6])
    WORKERS = int(sys.argv[6])
    OD.mkdir(parents=True, exist_ok=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    ok = PHASES[sys.argv[7]]()
    sys.exit(0 if ok else 3)
