"""T610: keep wrong word splits from steering the key, on our own cipher and Naibbe only. Plan: results/t610/plan.md.
Arms: a solves on the words with a sure split, b<m> marks doubtful units unknown (id -2), c<m> both; every word is then read with that key.
oracle (beside, decides nothing) solves on the words whose blind split is the true one.
Imports T587's and T423's code and edits none of it.
Usage (VOYNICH_ANNEAL, VOYNICH_ORDER=5, VOYNICH_INIT_NOISE=0.001, set):
  t610_solve.py REPO BIBLES WORK DL OUTDIR WORKERS precheck|control|arms [MOVES [RESTARTS]]"""
import collections, hashlib, json, math, os, random, struct, sys, tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t351_chunk_solve as C  # noqa: E402
import t420_naibbe_oracle as O  # noqa: E402
import t423_halves_solve as H  # noqa: E402
import t587_adapter as A  # noqa: E402
import t587_solve as T  # noqa: E402

S, bible_letters = C.S, C.bible_letters
HERE = Path(__file__).resolve().parent
T587 = HERE.parent / "results" / "t587"
TEXTS, SEEDS = ("t580", "t535", "naibbe"), (0, 1, 2)
ARMS = ("a", "b3", "b10", "c3", "c10", "oracle")
REFS = [(t, "mdl", s) for t in TEXTS for s in SEEDS] + [("naibbe", "true", s) for s in SEEDS]
SURE, EXTRA, UNKNOWN = "mdl6", 5, -2  # plan.md, amendment 1


def load_text(text, repo):
    """Pages of true unit words and the true letter per unit."""
    if text == "naibbe": return O.parse(repo)[:2]
    return A.convert(A.read(T587 / f"{text}_B_units.jsonl"))


def glyph_words(tpages):
    return [tuple(H.G.findall("".join(u[1] for u in w))) for pg in tpages for w in pg]


def strings(units):
    return tuple(u[1] for u in units)


def split_text(text, seed, gwords):
    """The seed's mdl units per word type, and the sure word types under each rule."""
    freq = collections.Counter(gwords)
    main = H.seg_mdl(freq, random.Random(f"587-{text}-seg-mdl-{seed}"))
    mdl = [main] + [H.seg_mdl(freq, random.Random(f"610-{text}-sure-{i}")) for i in range(EXTRA)]
    rules = dict(all7=mdl + [H.seg_closer(freq)], mdl6=mdl)
    return main, {k: {w for w in freq if len({strings(s[w]) for s in v}) == 1} for k, v in rules.items()}


def fit_stream(arm, words, sure):
    """words: unit tuples per word token; sure: a flag per word token. Returns the id per unit and unit -> id."""
    flat = [u for w in words for u in w]; ok = [s for w, s in zip(words, sure) for _ in w]
    total = collections.Counter(flat); in_sure = {u for u, s in zip(flat, ok) if s}
    kind, m = arm[:1], int(arm[1:] or 0)
    if kind == "a": doubt = [not s for s in ok]
    elif kind == "b": doubt = [total[u] < m or u not in in_sure for u in flat]
    elif kind == "c": doubt = [not s or total[u] < m for u, s in zip(flat, ok)]
    else: doubt = [False] * len(flat)
    count = collections.Counter(u for u, d in zip(flat, doubt) if not d)
    floor = 1 if m else S.MINCOUNT  # m replaces the solver's usual minimum
    tid = {u: i for i, u in enumerate(sorted((u for u in count if count[u] >= floor), key=lambda u: (-count[u], u)))}
    return [UNKNOWN if d else tid.get(u, -1) for u, d in zip(flat, doubt)], tid


def score(words, tw, truth, key, seq, lm):
    """Read every word with the key. A letter counts only where its word's split equals the true split (T587's metric)."""
    it = iter(truth); ys = [[next(it).translate(O.NORM) for _ in t] for t in tw]
    letter = lambda u: lm.al[key[u]].translate(O.NORM) if u in key else None
    votes = collections.defaultdict(collections.Counter)
    same = [strings(w) == strings(t) for w, t in zip(words, tw)]
    for w, y, s in zip(words, ys, same):
        if s:
            for u, c in zip(w, y):
                if u in key: votes[u][c] += 1
    best = {u: v.most_common(1)[0][0] for u, v in votes.items()}
    fit, at = [], 0
    for w in words: fit.append(all(x >= 0 for x in seq[at:at + len(w)])); at += len(w)
    n = dict(all=0, fit=0); hit = dict(all=0, fit=0); ceil = split_ceil = 0
    for w, y, s, f in zip(words, ys, same, fit):
        h = sum(letter(u) == c for u, c in zip(w, y)) if s else 0
        n["all"] += len(y); hit["all"] += h
        if f: n["fit"] += len(y); hit["fit"] += h
        if s: split_ceil += len(y); ceil += sum(best.get(u) == c for u, c in zip(w, y))
    nf = sum(fit)
    return dict(fit_words=nf / len(words), split_fit=sum(s and f for s, f in zip(same, fit)) / max(nf, 1), split_all=sum(same) / len(words),
                acc_fit=hit["fit"] / max(n["fit"], 1), acc_all=hit["all"] / n["all"], ceiling=ceil / n["all"], split_ceiling=split_ceil / n["all"])


def job(spec):
    text, arm, seed = spec; repo, bib, dl = H.ARGS; mx.setup(str(repo), str(dl))
    tpages, truth = load_text(text, repo); tw = [w for pg in tpages for w in pg]
    lm = O.lm_from(bible_letters(bib, "Latin", "tail"))
    rnd = random.Random(f"587-{text}-{'true' if arm == 'true' else 'mdl'}-{seed}")  # T587's solver seeds, so arms pair with its mdl runs
    sure_share = None
    if arm == "true":
        words = tw; flags = [True] * len(words)
    else:
        gwords = glyph_words(tpages); main, sure = split_text(text, seed, gwords)
        words = [main[g] for g in gwords]
        flags = [strings(w) == strings(t) for w, t in zip(words, tw)] if arm == "oracle" else [g in sure[SURE] for g in gwords]
        sure_share = sum(flags) / len(flags)
    seq, tid = fit_stream(dict(true="", mdl="", oracle="a").get(arm, arm), words, flags)
    s, K, _ = S.solve(seq, [-1] * len(seq), lm, rnd, False)
    key = {u: K[i] for u, i in tid.items()}
    order = getattr(lm, "order", 3)
    row = dict(text=text, arm=arm, seed=seed, sure_rule=SURE, used_words=sure_share, fit_units=sum(x >= 0 for x in seq) / len(seq),
               windows=sum(all(x >= 0 for x in seq[i + 1 - order:i + 1]) for i in range(order - 1, len(seq))) / len(seq),
               keyed=len(key), solve_score=s, order=order, moves=S.MOVES, restarts=S.RESTARTS, **score(words, tw, truth, key, seq, lm))
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)
    return row


def semantics(new, base):
    """Score mode on a small stream: ids -1 and -2 act alike in both binaries, and the sum is over fully known windows only."""
    rnd = random.Random(610); A_, order, n, nt = 4, 3, 60, 6
    lp = [-rnd.random() * 5 for _ in range(A_ ** order)]; q = [.25] * A_
    toks = [-2 if rnd.random() < .15 else rnd.randrange(nt) for _ in range(n)]; toks[0] = nt - 1
    key = [rnd.randrange(A_) for _ in range(nt)]
    letters = [key[t] if t >= 0 else None for t in toks]
    want = sum(lp[(letters[i - 2] * A_ + letters[i - 1]) * A_ + letters[i]] for i in range(order - 1, n) if None not in letters[i - 2:i + 1])
    mass = collections.Counter(x for x in letters if x is not None); tot = sum(mass.values())
    want_score = want - sum(m * math.log(m / (tot * q[c])) for c, m in mass.items())
    with tempfile.NamedTemporaryFile(suffix=".lp") as f:
        f.write(struct.pack(f"<{len(lp)}d", *lp)); f.flush()
        out = {}
        for unk in (-1, -2):
            body = " ".join(map(str, ["score", A_, 1.0, 0, 1, 0, 0, 2.0, .01, 0.0, order, f.name, n] + q + [unk if t < 0 else t for t in toks] + [-1] * n
                                + [nt] + [x for t in range(nt) for x in (1, t)] + [0] * (A_ * A_) + [0.5, 0, nt] + key + [1, 0]))
            for name, b in (("new", new), ("base", base)):
                out[f"{name} id {unk}"] = S.subprocess.run([b], input=body.encode(), capture_output=True, check=True).stdout.decode().split()
    ok = len({tuple(v) for v in out.values()}) == 1 and abs(float(out["new id -2"][0]) - want) < 1e-6 and abs(float(out["new id -2"][1]) - want_score) < 1e-6
    return dict(control="unknown id semantics (score mode)", unknown=sum(t < 0 for t in toks), tokens=n, expected=[want, want_score], got=out, passed=ok)


class Tap:
    """Stands in for t347's subprocess module: runs both binaries on the input it is given and keeps their raw stdout."""
    real, base, seen = S.subprocess, None, []

    @classmethod
    def run(cls, cmd, **kw):
        body = kw["input"]
        out = {name: cls.real.run([b], input=body.encode(), capture_output=True, check=True, env=kw.get("env")).stdout
               for name, b in (("new", cmd[0]), ("base", cls.base))}
        cls.seen.append((body, out))
        return cls.real.CompletedProcess(cmd, 0, out["new"].decode(), "")


def control_job(spec):
    which, base, od = spec
    if which == "true":
        r = T.job(("t580", "true", 0, None))
        return [dict(control="true splits, T580 seed 0, new binary", acc=r["acc"], bar=.98, passed=r["acc"] >= .98)]
    Tap.base = base; S.subprocess = Tap
    r = T.job(("t580", "mdl", 0, "mdl"))
    (body, out), = Tap.seen
    for name, b in out.items(): (Path(od) / f"control_mdl_s0.{name}.out").write_bytes(b)
    ids = body.split(); at = 13 + int(ids[1]); toks = ids[at:at + int(ids[12])]
    stored = next(x for x in S.load(T587 / "solve.jsonl") if (x["text"], x["arm"], x["seed"]) == ("t580", "mdl", 0))
    return [dict(control="byte-identical stdout, T587 mdl seed 0 input", input_bytes=len(body), tokens=len(toks), ids_minus1=toks.count("-1"), ids_minus2=toks.count("-2"), stdout_bytes=len(out["new"]),
                 sha256_new=hashlib.sha256(out["new"]).hexdigest(), sha256_base=hashlib.sha256(out["base"]).hexdigest(), passed=out["new"] == out["base"]),
            dict(control="mdl blind, T580 seed 0, new binary", acc=r["acc"], t587=stored["acc"], passed=round(r["acc"], 3) == .126 and r["acc"] == stored["acc"])]


def init(args, moves, restarts):
    H.init(args, moves, restarts)


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve(), int(sys.argv[6]), sys.argv[7]
    S.MOVES = int(sys.argv[8]) if len(sys.argv) > 8 else 1000000
    S.RESTARTS = int(sys.argv[9]) if len(sys.argv) > 9 else 128
    H.ARGS = (repo, bib, dl); O.ARGS = H.ARGS; od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    if phase == "precheck":
        md = ["| Text | Sure rule | Sure word tokens | Split right, all | Split right, sure | Arm | Fit units | Full windows |", "|---|---|---:|---:|---:|---|---:|---:|"]
        for text in TEXTS:
            tpages, _ = load_text(text, repo); tw = [w for pg in tpages for w in pg]; gwords = glyph_words(tpages)
            main, sure = split_text(text, 0, gwords); words = [main[g] for g in gwords]
            right = [strings(w) == strings(t) for w, t in zip(words, tw)]
            for rule in ("all7", "mdl6"):
                flags = [g in sure[rule] for g in gwords]
                for arm in ARMS[:-1]:
                    seq, _ = fit_stream(arm, words, flags)
                    md.append(f"| {text} | {rule} | {sum(flags) / len(flags):.3f} | {sum(right) / len(right):.3f} | {sum(r for r, f in zip(right, flags) if f) / sum(flags):.3f} | {arm} | "
                              f"{sum(x >= 0 for x in seq) / len(seq):.3f} | {sum(all(x >= 0 for x in seq[i - 4:i + 1]) for i in range(4, len(seq))) / len(seq):.4f} |")
        (od / "precheck.md").write_text("# T610 precheck: what each sure rule leaves to fit (mdl seed 0, no solve)\n\n" + "\n".join(md) + "\n"); print("\n".join(md))
        sys.exit(0)
    assert S.RUST, "set VOYNICH_ANNEAL"
    assert os.environ.get("VOYNICH_ORDER") == "5" and os.environ.get("VOYNICH_INIT_NOISE") == "0.001"
    base = S.RUST + ".base"
    if phase == "control":
        rows = [semantics(S.RUST, base)]
        sha = {n: hashlib.sha256(Path(p).read_bytes()).hexdigest() for n, p in (("new", S.RUST), ("base", base))}
        with ProcessPoolExecutor(min(workers, 2), initializer=init, initargs=(H.ARGS, S.MOVES, S.RESTARTS)) as ex:
            for rs in ex.map(control_job, [(w, base, str(od)) for w in ("mdl", "true")]): rows += rs
        (od / "control.json").write_text(json.dumps(dict(binaries=sha, moves=S.MOVES, restarts=S.RESTARTS, controls=rows), indent=1) + "\n")
        for r in rows: print(("pass" if r["passed"] else "FAIL"), {k: v for k, v in r.items() if k != "got"})
        sys.exit(0 if all(r["passed"] for r in rows) else 3)
    ctl = json.loads((od / "control.json").read_text())
    assert all(r["passed"] for r in ctl["controls"]), "a control failed"
    path = od / "arms.jsonl"; done = {(r["text"], r["arm"], r["seed"]) for r in S.load(path)}
    todo = [s for s in [(t, a, k) for t in TEXTS for a in ARMS for k in SEEDS] + REFS if s not in done]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(H.ARGS, S.MOVES, S.RESTARTS)) as ex, open(path, "a") as f:
        futs = [ex.submit(job, s) for s in todo]
        for fut in as_completed(futs):
            r = fut.result(); f.write(json.dumps(r) + "\n"); f.flush()
            print(f"{r['text']} {r['arm']} seed {r['seed']}: acc {r['acc_all']:.3f} fit words {r['fit_words']:.3f} windows {r['windows']:.3f}", file=sys.stderr, flush=True)
