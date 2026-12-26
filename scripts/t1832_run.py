"""T1832: blind llr solves of T1814's three ciphers with solver_obj at T1807's frozen search. Plan: results/t1832/plan.md.
No Voynich text and no held-out cipher.

Usage (env as scripts/t1832_env.sh):
  t1832_run.py REPO BIBLES CIPHERS DL OUTDIR inputs|control|score|truth|null
CIPHERS is the folder t1832_prep.py wrote."""
import collections, hashlib, json, math, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t1807_run as D  # noqa: E402
import t1832_prep as E  # noqa: E402

R, S, P, O, H, L, W = D.R, D.S, D.P, D.O, D.H, D.L, D.W
ROOT = Path(__file__).resolve().parent.parent
CIPHERS, SEEDS, NAME, WORKERS, NULL_BAR = ("a", "b", "c"), (0, 1, 2), "llr", 4, .15
P1 = ("blind", NAME, 0)
SPECS = [(c, ("true", NAME, 0)) for c in CIPHERS] + [(c, ("blind", NAME, k)) for k in SEEDS for c in CIPHERS]
TUNE_LOAD = R.load


def use(cdir, c):
    """Points T1807's driver at one cipher; "tune" is its own T580 cipher."""
    if c == "tune":
        R.load, D.TEXT = TUNE_LOAD, "t580"
        return None
    d = E.load(cdir / f"{c}.json")
    pages = [d["words"][k:k + 250] for k in range(0, len(d["words"]), 250)]
    text = f"t1814-{c}"
    R.load = lambda name, repo: (pages, list(d["truth"])) if name == text else TUNE_LOAD(name, repo)
    D.TEXT = text
    return d


def pool():
    return ProcessPoolExecutor(WORKERS, initializer=H.init, initargs=(H.ARGS, D.MOVES, D.RESTARTS))


def path(od, c, spec):
    return od / c / "states" / D.state_name(spec)


def read(od, c, spec):
    return json.loads(path(od, c, spec).read_text())


def job(cdir, od, c, spec):
    use(cdir, c)
    (od / c / "states").mkdir(parents=True, exist_ok=True)
    print(c, D.state_name(spec), "start", file=sys.stderr, flush=True)
    D.job(spec, od / c)


def inputs(cdir):
    """Hashes of what the solver reads for all 13 solves, the letter model's temporary path replaced."""
    S.MOVES, S.RESTARTS = D.MOVES, D.RESTARTS
    out = {}
    for c, spec in [("tune", P1)] + SPECS:
        use(cdir, c)
        kind, name, seed = spec
        lm, tw, truth, words, seq, tid, of, cands = D.cell(kind, seed)
        body = W.body(D.TEXT, seed, seq, lm, W.with_tail(of, cands, None, D.TEMPER, name))
        out[f"{c}/{D.state_name(spec)}"] = hashlib.sha256(body.replace(lm.lpf, "LPFILE").encode()).hexdigest()
        out["lpfile"] = hashlib.sha256(Path(lm.lpf).read_bytes()).hexdigest()
        D.drop(lm)
    print(json.dumps(out, sort_keys=True))


def control(cdir, od):
    with pool() as ex:
        ex.submit(job, cdir, od, "tune", P1).result()
    got = path(od, "tune", P1).read_bytes()
    want = (ROOT / "results/t1807/states" / D.state_name(P1)).read_bytes()
    r = json.loads(got)
    res = dict(passed=got == want, check="P1: T1807's blind llr seed 0 replayed, state byte-identical",
               sha256=hashlib.sha256(got).hexdigest(), t1807_sha256=hashlib.sha256(want).hexdigest(),
               acc=r["acc"], split_match=r["split_match"], objective=r["objective"])
    (od / "control.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))
    return res["passed"]


def score(cdir, od):
    assert json.loads((od / "control.json").read_text())["passed"], "the positive control failed"
    todo = [(c, s) for c, s in SPECS if not path(od, c, s).exists()]
    with pool() as ex:
        for fut in as_completed([ex.submit(job, cdir, od, c, s) for c, s in todo]):
            fut.result()


def llr(ids, K, lm):
    """objective_forecast.terms' llr, for any unit stream."""
    k = lm.order
    win = [i for i in range(k - 1, len(ids)) if all(t >= 0 for t in ids[i - k + 1:i + 1])]
    lmt = L.recompute(ids, K, lm) * len(win)
    q = [max(lm.freq[c], 1e-6) for c in range(len(lm.al))]
    null = sum(math.log(q[K[ids[i]]]) for i in win)
    n = collections.Counter(t for t in ids if t >= 0)
    m = collections.Counter()
    for t, c in n.items():
        m[K[t]] += c
    M = sum(n.values())
    share = sum(v * math.log(v / (M * q[c])) for c, v in m.items())
    unit = sum(v * math.log(v / M) for v in n.values())
    return lmt - null - share + unit


def hits(end, tw, truth, key, lm, units):
    """T587's count over the tokens of the named true units: (right, all)."""
    it, hit, n = iter(truth), 0, 0
    for word, true in zip(end, tw):
        same = P.strings(word) == P.strings(true)
        for i, unit in enumerate(true):
            letter = next(it).translate(O.NORM)
            if unit in units:
                n += 1
                if same and word[i] in key:
                    hit += lm.al[key[word[i]]].translate(O.NORM) == letter
    return hit, n


def truth_job(cdir, od, c):
    d = use(cdir, c)
    lm, tw, truth, words, seq, tid, of, cands = D.cell("true", 0)
    end, ids = L.final(of, cands, [0] * len(cands), seq, words)
    true = read(od, c, ("true", NAME, 0))
    mine = llr(ids, true["K"], lm)
    rel = abs(true["objective"] - mine) / abs(mine)
    assert rel <= 1e-6, ("true-splits objective differs", c, true["objective"], mine)
    votes, it = collections.defaultdict(collections.Counter), iter(truth)
    for w in tw:
        for u in w:
            votes[u][next(it).translate(O.NORM)] += 1
    ix = {}
    for i, ch in enumerate(lm.al):
        ix.setdefault(ch.translate(O.NORM), i)
    K = [0] * len(tid)
    for u, i in tid.items():
        K[i] = ix[votes[u].most_common(1)[0][0]]
    common = P.score(end, tw, truth, {u: K[i] for u, i in tid.items()}, ids, lm)
    out = dict(cipher=c, true_solve=dict(acc=true["acc"], objective=true["objective"], rel=rel),
               common_letter=dict(acc=common["acc_all"], objective=llr(ids, K, lm)), blind=[])
    every = {u for w in tw for u in w}
    states = [(("true", NAME, 0), end, tid, true)]
    D.drop(lm)
    for seed in SEEDS:
        spec = ("blind", NAME, seed)
        r = read(od, c, spec)
        lm, tw, truth, words, seq, tid, of, cands = D.cell("blind", seed)
        end, ids = L.final(of, cands, r["choice"], seq, words)
        held = 0
        for w, t in zip(of, tw):
            held += len(t) if any(P.strings(o) == P.strings(t) for o, _ in cands[w]) else 0
        states.append((spec, end, tid, r))
        out["blind"].append(dict(seed=seed, ceiling_lattice=held / len(truth)))
        D.drop(lm)
    for (spec, end, tid, r), row in zip(states, [out["true_solve"]] + out["blind"]):
        key = {u: r["K"][i] for u, i in tid.items()}
        hit, n = hits(end, tw, truth, key, lm, every)
        assert n == len(truth) and abs(hit / n - r["acc"]) < 1e-12, "the token count differs from T587's"
        if d["marked"]:
            hit, n = hits(end, tw, truth, key, lm, d["marked"])
            row.update(acc_marked=hit / n, marked_tokens=n)
    return out


def truth(cdir, od):
    with pool() as ex:
        rows = list(ex.map(truth_job, [cdir] * 3, [od] * 3, CIPHERS))
    (od / "truth.json").write_text(json.dumps(rows, indent=1) + "\n")
    print(json.dumps(rows, indent=1))


def null_job(cdir, od, c, spec):
    use(cdir, c)
    return dict(cipher=c, **D.null_job(spec, od / c))


def null(cdir, od):
    jobs = [(c, s) for c, s in SPECS if s[0] == "blind"]
    with pool() as ex:
        rows = list(ex.map(null_job, [cdir] * 9, [od] * 9, *zip(*jobs)))
    passed = all(r["mean"] < NULL_BAR for r in rows)
    (od / "null.json").write_text(json.dumps(dict(bar=NULL_BAR, passed=passed, rows=rows), indent=1) + "\n")
    for r in rows:
        print(f"{r['cipher']} {r['seed']}: acc {r['acc']:.3f} null mean {r['mean']:.3f} q99 {r['q99']:.3f} max {r['max']:.3f}")
    print("negative control passed:", passed)
    return passed


if __name__ == "__main__":
    a = sys.argv[1:]
    repo, bib, cdir, dl, od = (Path(x).resolve() for x in a[:5])
    H.ARGS = O.ARGS = (repo, bib, dl)
    mx.setup(str(repo), str(dl))
    od.mkdir(parents=True, exist_ok=True)
    phase = a[5]
    if phase == "inputs":
        inputs(cdir)
    elif phase == "score":
        score(cdir, od)
    elif phase == "truth":
        truth(cdir, od)
    else:
        sys.exit(0 if dict(control=control, null=null)[phase](cdir, od) else 3)
