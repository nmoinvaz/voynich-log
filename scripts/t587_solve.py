"""T587: can a text of the T580 kind be read with its tables and plaintext hidden? Plan: results/t587/plan.md.
Arms per text and seed: true units, blind mdl units, blind closer units, and the better blind segmenter with the letters of the units of the
10, 50 and 100 commonest word types given. Scoring is T423's naibbe_job: a letter counts only where the blind split of its word equals the
true split and the solved letter is right (j=i, v=u); given letters are left out of numerator and denominator.
Usage (VOYNICH_ANNEAL, VOYNICH_ORDER, VOYNICH_INIT_NOISE set): t587_solve.py REPO BIBLES WORK DL OUTDIR WORKERS blind|crib|report [MOVES [RESTARTS]]"""
import collections, json, os, random, statistics, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t351_chunk_solve as C  # noqa: E402
import t420_naibbe_oracle as O  # noqa: E402
import t423_halves_solve as H  # noqa: E402
import t587_adapter as A  # noqa: E402

S, bible_letters = C.S, C.bible_letters
TEXTS, SEEDS, BLIND, CRIBS = ("t580", "t535"), (0, 1, 2), ("mdl", "closer"), (10, 50, 100)
NAME = {"t580": "T580 B seed 900", "t535": "T535 B seed 610"}
RES = Path(__file__).resolve().parent.parent / "results" / "t587"
SHOW = 400


def given_letters(truth, tw_pages, bw_pages, words_k, lm, tid):
    """The unit types fixed for the k commonest word types: the unit's most common true letter over tokens split as the cipher did."""
    count = collections.Counter("".join(u[1] for u in w) for pg in tw_pages for w in pg)
    top = {w for w, _ in sorted(count.items(), key=lambda kv: (-kv[1], kv[0]))[:words_k]}
    ix = {}
    for i, c in enumerate(lm.al): ix.setdefault(c.translate(O.NORM), i)
    votes, it = collections.defaultdict(collections.Counter), iter(truth)
    for tpg, bpg in zip(tw_pages, bw_pages):
        for tw, bw in zip(tpg, bpg):
            ys = [next(it) for _ in tw]
            if "".join(u[1] for u in tw) in top and [u[1] for u in tw] == [u[1] for u in bw]:
                for u, y in zip(bw, ys): votes[u][y.translate(O.NORM)] += 1
    fixed = {}
    for u, v in votes.items():
        letter = min(v, key=lambda c: (-v[c], c))
        if u in tid and letter in ix: fixed[tid[u]] = ix[letter]
    return fixed


def job(spec):
    text, arm, seed, seg = spec; repo, bib, dl = H.ARGS; mx.setup(str(repo), str(dl))
    tpages, truth = A.convert(A.read(RES / f"{text}_B_units.jsonl"))
    lm = O.lm_from(bible_letters(bib, "Latin", "tail")); rnd = random.Random(f"587-{text}-{arm}-{seed}")
    if arm == "true":
        bp, tt = tpages, list(truth)
    else:
        gp = [[tuple(H.G.findall("".join(u[1] for u in w))) for w in pg] for pg in tpages]
        bp = H.segment(gp, seg, random.Random(f"587-{text}-seg-{seg}-{seed}")); tt, it = [], iter(truth)
        for tpg, bpg in zip(tpages, bp):
            for tw, bw in zip(tpg, bpg):
                ys = [next(it) for _ in tw]
                tt += ys if [u[1] for u in tw] == [u[1] for u in bw] else [None] * len(bw)
    seq, nt = C.stream(bp); fixed = {}
    if arm.startswith("crib"):
        toks = [u for pg in bp for w in pg for u in w]; c = collections.Counter(toks)
        tid = {t: i for i, t in enumerate(sorted((t for t in c if c[t] >= S.MINCOUNT), key=lambda t: (-c[t], t)))}
        fixed = given_letters(truth, tpages, bp, int(arm[4:]), lm, tid)
    s, K, _ = S.solve(seq, [-1] * len(seq), lm, rnd, False, None, fixed or None)
    L = [K[t] if t >= 0 else -1 for t in seq]
    hit = given = 0
    for t, x, y in zip(seq, L, tt):
        if y is None: continue
        if t in fixed: given += 1
        elif x >= 0 and lm.al[x].translate(O.NORM) == y.translate(O.NORM): hit += 1
    match = sum(1 for tpg, bpg in zip(tpages, bp) for tw, bw in zip(tpg, bpg) if [u[1] for u in tw] == [u[1] for u in bw])
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)
    return dict(text=text, arm=arm, seed=seed, seg=seg, order=getattr(lm, "order", 3), acc=hit / (len(truth) - given), given=given / len(truth),
                fixed_types=len(fixed), split_match=match / sum(len(pg) for pg in tpages), types=nt, known=sum(t >= 0 for t in seq) / len(seq), score=s,
                solved="".join(lm.al[x] if x >= 0 else "." for x in L[:SHOW]), true="".join(y if y is not None and len(y) == 1 else "." for y in tt[:SHOW]))


def init(args, moves, restarts):
    H.init(args, moves, restarts)


def run(specs, workers, path):
    done = {(r["text"], r["arm"], r["seed"]) for r in S.load(path)} if path.exists() else set()
    todo = [s for s in specs if s[:3] not in done]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(H.ARGS, S.MOVES, S.RESTARTS)) as ex, open(path, "a") as f:
        futs = [ex.submit(job, s) for s in todo]
        for fut in as_completed(futs):
            r = fut.result(); f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            print(f"{r['text']} {r['arm']} seed {r['seed']}: acc {r['acc']:.3f} given {r['given']:.3f} split {r['split_match']:.3f}", file=sys.stderr, flush=True)


def medians(rows):
    by = collections.defaultdict(list)
    for r in rows: by[r["text"], r["arm"]].append(r["acc"])
    return {k: statistics.median(v) for k, v in by.items()}


def better(rows, text):
    med = medians(rows); a = {s: med.get((text, s), -1) for s in BLIND}
    return "closer" if a["closer"] > a["mdl"] else "mdl"


def report(od):
    rows = S.load(od / "solve.jsonl"); med = medians(rows); seg = {t: better(rows, t) for t in TEXTS}
    arms = ["true", "mdl", "closer", "crib10", "crib50", "crib100"]
    md = ["# T587: can a T580-kind text be read blind?\n",
          f"Solver: T347 Rust, {S.RESTARTS} restarts x {S.MOVES:,} moves, units seen {S.MINCOUNT}+ times, letter model order {S.ORDER}, Latin Bible model, init noise {os.environ.get('VOYNICH_INIT_NOISE')}.\n",
          "Accuracy: letters right over letters scored; a letter counts only where its word's blind split equals the true split. Given letters are left out.\n",
          "## Accuracy per arm, text and seed\n", "| Text | Arm | Seed 0 | Seed 1 | Seed 2 | Median | Letters given | Words split as the cipher did (seed 0) |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    for t in TEXTS:
        for a in arms:
            rs = sorted((r for r in rows if r["text"] == t and r["arm"] == a), key=lambda r: r["seed"])
            if not rs: continue
            md.append(f"| {NAME[t]} | {a}{' (' + seg[t] + ')' if a.startswith('crib') else ''} | " + " | ".join(f"{r['acc']:.3f}" for r in rs) + f" | {med[t, a]:.3f} | {statistics.median(r['given'] for r in rs):.3f} | {rs[0]['split_match']:.3f} |")
    t = "t580"; blind = med.get((t, seg[t])); true = med.get((t, "true")); c100 = med.get((t, "crib100"))
    cond = {"Decodable blind": blind is not None and blind >= .60, "Crib needed": blind is not None and blind < .15 and c100 is not None and c100 >= .60,
            "Out of reach for this solver": true is not None and true < .60}
    hold = [k for k, v in cond.items() if v]; verdict = hold[0] if hold else "Undecided"
    f = lambda x: "-" if x is None else f"{x:.3f}"
    md += ["\n## Verdict (T580 B, the rule fixed in plan.md)\n", "| Quantity | Value |", "|---|---:|",
           f"| T580 blind median, better segmenter ({seg[t]}) | {f(blind)} |", f"| T580 true-units median | {f(true)} |", f"| T580 crib100 median | {f(c100)} |",
           f"\nVerdict: **{verdict}**." + (f" Conditions also met: {', '.join(hold[1:])}; the first in the table's order decides." if len(hold) > 1 else ""),
           "\nT535 is reported beside it and does not decide.\n", f"Better blind segmenter per text: " + ", ".join(f"{NAME[x]} {seg[x]}" for x in TEXTS) + ".\n",
           f"## First {SHOW} solved letters of the best and worst run of each text\n"]
    for t in TEXTS:
        rs = [r for r in rows if r["text"] == t]
        if not rs: continue
        for label, r in (("best", max(rs, key=lambda r: r["acc"])), ("worst", min(rs, key=lambda r: r["acc"]))):
            md += [f"### {NAME[t]}, {label}: {r['arm']} seed {r['seed']}, accuracy {r['acc']:.3f}\n", "Solved (`.` unknown):", f"```\n{r['solved']}\n```",
                   "True letters at the same positions (`.` where the blind split differs):", f"```\n{r['true']}\n```"]
    (od / "t587.md").write_text("\n".join(md) + "\n"); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    S.MOVES = int(sys.argv[8]) if len(sys.argv) > 8 else S.MOVES
    S.RESTARTS = int(sys.argv[9]) if len(sys.argv) > 9 else 8
    H.ARGS = (repo, bib, dl); O.ARGS = H.ARGS; od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    assert S.RUST, "set VOYNICH_ANNEAL"
    if phase == "blind":
        run([(t, a, k, a if a in BLIND else None) for t in TEXTS for k in SEEDS for a in ("true",) + BLIND], workers, od / "solve.jsonl")
    elif phase == "crib":
        rows = S.load(od / "solve.jsonl")
        run([(t, f"crib{k}", s, better(rows, t)) for t in TEXTS for s in SEEDS for k in CRIBS], workers, od / "solve.jsonl")
    else:
        report(od)
