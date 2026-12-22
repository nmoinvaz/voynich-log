"""T814 stage 1 solves. Plan: results/t814/plan.md.

The positive control of issue #417: can seg_lift plus the T423/T587 solver read full-model
(T580/T535) ciphers of the Latin Bible, Pliny 20-27 and the Italian Bible at the Voynich
sections' sizes? Latin is the tune control; Pliny and Italian are untouched test controls.
Pass rule, fixed by the coordinator: letter accuracy >= .60 in every Pliny and Italian cell.

A cell is (style, plaintext, section). Units come from OUTDIR/units/<style>_<plain>_<section>.jsonl.
Scoring is T587's: a letter counts only where the blind split of its word equals the cipher's
true split and the solved letter is right; accuracy = hits / letters scored.

Usage (VOYNICH_ANNEAL, VOYNICH_ORDER, VOYNICH_INIT_NOISE set):
  t814_stage1.py REPO BIBLES WORK DL OUTDIR WORKERS solve|report [MOVES [RESTARTS]]
"""
import collections, json, os, random, statistics, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t351_chunk_solve as C  # noqa: E402
import t420_naibbe_oracle as O  # noqa: E402
import t587_adapter as A  # noqa: E402
import t814_seg as T  # noqa: E402

S, bible_letters = C.S, C.bible_letters
H = T
STYLES, PLAINS, SECTIONS, SEEDS = ("t580", "t535"), ("latin", "pliny", "italian"), ("A", "B"), (0, 1, 2)
ARMS = ("true", "lift")
NAME = {"latin": "Latin Bible", "pliny": "Pliny 20-27", "italian": "Italian Bible"}
BIAS = {"A": 2.0, "B": 5.0}  # seg_lift's MDL new-unit penalty, tuned per section size on Latin only
SHOW = 400


def unit_path(od, style, plain, section):
    return od / "units" / f"{style}_{plain}_{section}.jsonl"


def job(spec):
    style, plain, section, arm, seed = spec; repo, bib, dl = ARGS; mx.setup(str(repo), str(dl))
    tpages, truth = A.convert(A.read(unit_path(OUT, style, plain, section)))
    lm = O.lm_from(bible_letters(bib, "Latin", "tail")); rnd = random.Random(f"814-{style}-{plain}-{section}-{arm}-{seed}")
    if arm == "true":
        bp, tt = tpages, list(truth)
    else:
        gp = [[tuple(T.G.findall("".join(u[1] for u in w))) for w in pg] for pg in tpages]
        bp = T.seg_lift(gp, random.Random(f"814-{style}-{plain}-seg"), bias=BIAS[section]); tt, it = [], iter(truth)
        for tpg, bpg in zip(tpages, bp):
            for tw, bw in zip(tpg, bpg):
                ys = [next(it) for _ in tw]
                tt += ys if [u[1] for u in tw] == [u[1] for u in bw] else [None] * len(bw)
    seq, nt = C.stream(bp)
    s, K, _ = S.solve(seq, [-1] * len(seq), lm, rnd, False)
    L = [K[t] if t >= 0 else -1 for t in seq]
    hit = 0
    for t, x, y in zip(seq, L, tt):
        if y is None: continue
        if x >= 0 and lm.al[x].translate(O.NORM) == y.translate(O.NORM): hit += 1
    match = sum(1 for tpg, bpg in zip(tpages, bp) for tw, bw in zip(tpg, bpg) if [u[1] for u in tw] == [u[1] for u in bw])
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)
    return dict(style=style, plain=plain, section=section, arm=arm, seed=seed, order=getattr(lm, "order", 3),
                acc=hit / len(truth), split_match=match / sum(len(pg) for pg in tpages), types=nt,
                known=sum(t >= 0 for t in seq) / len(seq), score=s, words=sum(len(pg) for pg in tpages),
                solved="".join(lm.al[x] if x >= 0 else "." for x in L[:SHOW]),
                true="".join(y if y is not None and len(y) == 1 else "." for y in tt[:SHOW]))


def init(args, moves, restarts, out):
    global ARGS, OUT
    ARGS, OUT = args, out; S.init(args, moves, restarts)


def run(specs, workers, path):
    done = {(r["style"], r["plain"], r["section"], r["arm"], r["seed"]) for r in (S.load(path) if path.exists() else [])}
    todo = [s for s in specs if s[:5] not in done]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(ARGS, S.MOVES, S.RESTARTS, OUT)) as ex, open(path, "a") as f:
        futs = [ex.submit(job, s) for s in todo]
        for fut in as_completed(futs):
            r = fut.result(); f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            print(f"{r['style']} {r['plain']} {r['section']} {r['arm']} seed {r['seed']}: acc {r['acc']:.3f} split {r['split_match']:.3f}", file=sys.stderr, flush=True)


def report(od):
    rows = S.load(od / "solve.jsonl")
    md = ["# T814 stage 1: positive control (issue #417)\n",
          f"Solver: T347 Rust, {S.RESTARTS} restarts x {S.MOVES:,} moves, units seen {S.MINCOUNT}+ times, "
          f"letter model order {S.ORDER} on the Latin Bible tail, init noise {os.environ.get('VOYNICH_INIT_NOISE', '?')}.\n",
          "Accuracy = letters right over letters scored; a letter counts only where the blind word split equals the cipher's true split.\n",
          "seg_lift tuned on the Latin Bible only; Pliny and Italian are untouched test controls.\n",
          "## Accuracy by cell, arm and seed\n",
          "| Style | Plaintext | Section | Arm | Seed 0 | Seed 1 | Seed 2 | Median | Split-match (seed 0) |",
          "|---|---|---|---|---:|---:|---:|---:|---:|"]
    for style in STYLES:
        for plain in PLAINS:
            for section in SECTIONS:
                for arm in ARMS:
                    rs = sorted((r for r in rows if r["style"] == style and r["plain"] == plain and r["section"] == section and r["arm"] == arm), key=lambda r: r["seed"])
                    if not rs: continue
                    med = statistics.median(r["acc"] for r in rs)
                    md.append(f"| {style} | {NAME[plain]} | {section} | {arm} | " + " | ".join(f"{r['acc']:.3f}" for r in rs) +
                              f" | {med:.3f} | {rs[0]['split_match']:.3f} |")
    tests = [r for r in rows if r["plain"] in ("pliny", "italian") and r["arm"] == "lift"]
    cells = {}
    for r in tests: cells.setdefault((r["style"], r["plain"], r["section"]), []).append(r["acc"])
    passing, failing = [], []
    for k, v in sorted(cells.items()):
        (failing if statistics.median(v) < .60 else passing).append((k, statistics.median(v)))
    verdict = "passes" if not failing else "control-failed"
    md += ["\n## Verdict\n",
           "Pass rule (fixed by the coordinator): letter accuracy >= .60 in every Pliny and Italian cell (median over 3 seeds).\n",
           f"Verdict: **{verdict}**.",
           ("All 8 Pliny+Italian cells reach .60." if not failing else
            " Cells below .60: " + ", ".join(f"{s} {NAME[p]} {x}: {m:.3f}" for (s, p, x), m in failing) + "."),
           "\n## First letters of the best and worst lift runs per test cell\n"]
    for style in STYLES:
        for plain in PLAINS:
            for section in SECTIONS:
                rs = [r for r in rows if r["style"] == style and r["plain"] == plain and r["section"] == section and r["arm"] == "lift"]
                if not rs: continue
                for label, r in (("best", max(rs, key=lambda r: r["acc"])), ("worst", min(rs, key=lambda r: r["acc"]))):
                    md += [f"### {style} {NAME[plain]} {section}, {label}: seed {r['seed']}, accuracy {r['acc']:.3f}\n",
                           "Solved (`.` unknown):", f"```\n{r['solved']}\n```",
                           "True letters (`.` where the blind split differs):", f"```\n{r['true']}\n```"]
    (od / "stage1.md").write_text("\n".join(md) + "\n"); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    S.MOVES = int(sys.argv[8]) if len(sys.argv) > 8 else S.MOVES
    S.RESTARTS = int(sys.argv[9]) if len(sys.argv) > 9 else 8
    ARGS = (repo, bib, dl); OUT = od; od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    assert S.RUST, "set VOYNICH_ANNEAL"
    if phase == "solve":
        specs = [(style, plain, section, arm, seed)
                 for style in STYLES for plain in PLAINS for section in SECTIONS for arm in ARMS for seed in SEEDS]
        run(specs, workers, od / "solve.jsonl")
    else:
        report(od)