"""T642: on T610's streams, does the best possible key outscore the key the search found? Plan: results/t642/plan.md.
Imports T610's and T436's code and edits neither. Only the control phase searches: one rerun per arm, to get a found key.
Usage (VOYNICH_ANNEAL, VOYNICH_ORDER=5, VOYNICH_INIT_NOISE=0.001 set):
  t642.py REPO BIBLES WORK DL OUTDIR WORKERS precheck|control|score"""
import collections, json, os, random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t436_order5_diag as D  # noqa: E402
import t610_solve as Q  # noqa: E402

S, C, H, O = Q.S, Q.C, Q.H, Q.O
RESULTS = Path(__file__).resolve().parent.parent / "results"
TEXTS, SEEDS = ("t580", "t535"), (0, 1, 2)
ARMS = ("mdl", "a", "b3", "b10", "c3", "c10", "oracle", "true")
CELLS = [(t, a, s) for t in TEXTS for a in ARMS for s in SEEDS]
RERUN = [("t580", a, 2 if a == "oracle" else 0) for a in ARMS]
READING = [("t580", "oracle", 2), ("t535", "oracle", 0), ("t535", "oracle", 2)]  # oracle cells reading .95+ of their fit words


def stored(spec):
    """T610's row for the cell, or T587's true-splits row for T580 and T535."""
    text, arm, seed = spec
    name, field = (("t587/solve.jsonl", "score") if arm == "true" else ("t610/arms.jsonl", "solve_score"))
    r = next(x for x in S.load(RESULTS / name) if (x["text"], x["arm"], x["seed"]) == spec)
    return dict(score=r[field], acc=r["acc" if arm == "true" else "acc_all"], row=r)


def build(spec):
    """T610's fit stream for a cell, rebuilt as its job() does and checked against the stored row."""
    text, arm, seed = spec; repo, bib, dl = H.ARGS; mx.setup(str(repo), str(dl))
    tpages, truth = Q.load_text(text, repo); tw = [w for pg in tpages for w in pg]
    lm = O.lm_from(Q.bible_letters(bib, "Latin", "tail"))
    if arm == "true":
        words = tw; flags = [True] * len(words)
    else:
        gwords = Q.glyph_words(tpages); main, sure = Q.split_text(text, seed, gwords)
        words = [main[g] for g in gwords]
        flags = [Q.strings(w) == Q.strings(t) for w, t in zip(words, tw)] if arm == "oracle" else [g in sure[Q.SURE] for g in gwords]
    seq, tid = Q.fit_stream(dict(true="", mdl="", oracle="a").get(arm, arm), words, flags)
    order = lm.order
    nsc = sum(all(x >= 0 for x in seq[i + 1 - order:i + 1]) for i in range(order - 1, len(seq)))
    st = stored(spec); r = st["row"]; fit = sum(x >= 0 for x in seq) / len(seq)
    if arm == "true": assert (len(tid), fit) == (r["types"], r["known"]), spec
    else: assert (len(tid), fit, nsc / len(seq)) == (r["keyed"], r["fit_units"], r["windows"]), spec
    return dict(tw=tw, truth=truth, lm=lm, words=words, seq=seq, tid=tid, nsc=nsc, stored=st)


def best_keys(b):
    """The best key (majority true letter over fit tokens), T610's ceiling key (over every rightly split word), and what needed the fallback."""
    lm, seq, tid = b["lm"], b["seq"], b["tid"]

    it = iter(b["truth"]); ys = [[next(it) for _ in t] for t in b["tw"]]
    fit, ceil, over = (collections.defaultdict(collections.Counter) for _ in range(3))
    pos = 0
    for w, t, y in zip(b["words"], b["tw"], ys):
        same = Q.strings(w) == Q.strings(t)
        chars = [c for u, c in zip(t, y) for _ in u[1]]
        assert len(chars) == sum(len(u[1]) for u in w)
        a = 0
        for k, u in enumerate(w):
            if same and u in tid and D.idx(lm, y[k]) is not None:
                ceil[tid[u]][D.idx(lm, y[k])] += 1
                if seq[pos] >= 0: fit[seq[pos]][D.idx(lm, y[k])] += 1
            if seq[pos] >= 0:
                for c in chars[a:a + len(u[1])]:
                    if D.idx(lm, c) is not None: over[seq[pos]][D.idx(lm, c)] += 1
            a += len(u[1]); pos += 1
    pick = lambda v: min(v, key=lambda c: (-v[c], c))
    nt = len(tid)
    best = [pick(fit[i] or over[i]) for i in range(nt)]
    ceiling = [pick(ceil[i] or over[i]) for i in range(nt)]
    bare = {i for i in range(nt) if not fit[i]}
    info = dict(keyed=nt, no_truth_units=len(bare), no_truth_tokens=sum(x in bare for x in seq) / max(1, sum(x >= 0 for x in seq)),
                keys_differ=sum(x != y for x, y in zip(best, ceiling)))
    return best, ceiling, bare, info


def scored(b, K, Sh=(0,)):
    """Score mode: (letter-model sum, sum less the letter-share penalty), both per window."""
    ts, obj = D.score_rust(b["seq"], [-1] * len(b["seq"]), b["lm"], K, list(Sh))
    return ts / b["nsc"], obj / b["nsc"]


def accuracy(b, K):
    return Q.score(b["words"], b["tw"], b["truth"], {u: K[i] for u, i in b["tid"].items()}, b["seq"], b["lm"])["acc_all"]


def done(b):
    if hasattr(b["lm"], "lpf"): os.unlink(b["lm"].lpf)


def precheck(spec):
    b = build(spec); info = best_keys(b)[3]; done(b)
    return dict(text=spec[0], arm=spec[1], seed=spec[2], windows=b["nsc"], **info)


def cell(spec, key=None):
    b = build(spec); best, ceiling, bare, info = best_keys(b)
    ts, obj = scored(b, best); cts, cobj = scored(b, ceiling); st = b["stored"]
    row = dict(text=spec[0], arm=spec[1], seed=spec[2], windows=b["nsc"], **info, found_ts=st["score"], found_acc=st["acc"],
               best_ts=ts, best_obj=obj, best_acc=accuracy(b, best), ceiling_ts=cts, ceiling_obj=cobj, ceiling_acc=accuracy(b, ceiling),
               stored_ceiling=st["row"].get("ceiling"))
    if key:  # T436's fallback, where the found key is at hand
        row["fallback_ts"] = scored(b, [key[i] if i in bare else c for i, c in enumerate(best)])[0]
    done(b)
    return row


def rerun(spec):
    """The stored solve again, with T610's seeds, to get the key it found."""
    text, arm, seed = spec; b = build(spec)
    rnd = random.Random(f"587-{text}-{'true' if arm == 'true' else 'mdl'}-{seed}")
    s, K, Sh = S.solve(b["seq"], [-1] * len(b["seq"]), b["lm"], rnd, False)
    ts, obj = scored(b, K, Sh); st = b["stored"]["score"]
    row = dict(text=text, arm=arm, seed=seed, stored=st, rerun=s, score_mode=ts, found_obj=obj, key=K,
               passed=abs(s - st) < 1e-9 and abs(ts - st) < 1e-9)
    done(b)
    return row


def init(args):
    H.init(args, 1_000_000, 128); H.ARGS = O.ARGS = args


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve(), int(sys.argv[6]), sys.argv[7]
    args = (repo, bib, dl); init(args); od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    assert S.RUST and os.environ.get("VOYNICH_ORDER") == "5" and os.environ.get("VOYNICH_INIT_NOISE") == "0.001"
    with ProcessPoolExecutor(workers, initializer=init, initargs=(args,)) as ex:
        if phase == "precheck":
            md = ["| Text | Arm | Seed | Windows | Keyed units | Units with no true letter | Their share of fit tokens | Best and ceiling key differ |",
                  "|---|---|---:|---:|---:|---:|---:|---:|"]
            md += [f"| {r['text']} | {r['arm']} | {r['seed']} | {r['windows']} | {r['keyed']} | {r['no_truth_units']} | {r['no_truth_tokens']:.4f} | {r['keys_differ']} |"
                   for r in ex.map(precheck, CELLS)]
            (od / "precheck.md").write_text("# T642 precheck: units the best key has no true letter for (no scoring)\n\n" + "\n".join(md) + "\n"); print("\n".join(md))
        elif phase == "control":
            runs = list(ex.map(rerun, RERUN)); reading = list(ex.map(cell, READING))
            for r in reading:
                r["gap"] = abs(r["best_ts"] - r["found_ts"]) / abs(r["found_ts"]); r["passed"] = r["gap"] <= .01
            (od / "control.json").write_text(json.dumps(dict(reruns=runs, reading=reading)) + "\n")
            for r in runs: print("pass" if r["passed"] else "FAIL", "rerun", r["text"], r["arm"], r["seed"], f"stored {r['stored']:.10f} rerun {r['rerun']:.10f} score mode {r['score_mode']:.10f}")
            for r in reading: print("pass" if r["passed"] else "FAIL", "reading", r["text"], r["arm"], r["seed"], f"best {r['best_ts']:.6f} found {r['found_ts']:.6f} gap {r['gap']:.4%}")
            sys.exit(0 if all(r["passed"] for r in runs + reading) else 3)
        else:
            ctl = json.loads((od / "control.json").read_text())
            assert all(r["passed"] for r in ctl["reruns"]), "the rerun control failed"  # the reading-cell failure is reported, see plan.md
            found = {(r["text"], r["arm"], r["seed"]): r for r in ctl["reruns"]}
            with open(od / "scores.jsonl", "w") as f:
                for r in ex.map(cell, CELLS, [found.get(c, {}).get("key") for c in CELLS]):
                    r["found_obj"] = found.get((r["text"], r["arm"], r["seed"]), {}).get("found_obj")
                    f.write(json.dumps(r) + "\n"); f.flush()
                    print(f"{r['text']} {r['arm']} seed {r['seed']}: best - found {r['best_ts'] - r['found_ts']:+.4f}", file=sys.stderr, flush=True)
