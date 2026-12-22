"""T645: how many wrong word splits can the solver stand? Plan: results/t645/plan.md.
Start from the true type-level split of every word type, give a set share of the types mdl gets wrong mdl's split, solve once.
Imports T587's adapter, T597's solve and score and T423's segmenter, and edits none of them.
Usage (VOYNICH_ANNEAL, VOYNICH_ORDER=5, VOYNICH_INIT_NOISE=0.001 set):
  t645_solve.py REPO BIBLES WORK DL OUTDIR WORKERS control|main|report [MOVES [RESTARTS]]"""
import collections, json, os, random, statistics, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t420_naibbe_oracle as O  # noqa: E402
import t423_halves_solve as H  # noqa: E402
import t587_adapter as A  # noqa: E402
import t597_loop as L  # noqa: E402

S, bible_letters = L.S, L.bible_letters
HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
TEXTS = ("t580", "t535")
LABEL = {"t580": "T580 B seed 900", "t535": "T535 B seed 610"}
SHARES = (0, 25, 50, 75, 100)
DRAWS = {0: 1, 25: 2, 50: 2, 75: 2, 100: 1}
SEEDS = (0, 1, 2)
BREAK_AT, WORTH, NOT_WORTH, CEIL_TOL = .60, .85, .95, .02


def cells(shares):
    return [(t, sh, d, s) for t in TEXTS for sh in shares for d in range(DRAWS[sh]) for s in SEEDS]


def norm(units):
    return (("P", units[0][1]), ("S", units[1][1])) if len(units) == 2 else (("W", "".join(u[1] for u in units)),)


def job(spec):
    text, share, draw, seed, path = spec; repo, bib, dl = H.ARGS; mx.setup(str(repo), str(dl)); t0 = time.time()
    tpages, truth = A.convert(A.read(RESULTS / "t587" / f"{text}_B_units.jsonl"))
    lm = O.lm_from(bible_letters(bib, "Latin", "tail"))
    tw = [w for pg in tpages for w in pg]; gwords = [tuple(H.G.findall("".join(u[1] for u in w))) for w in tw]
    true_s, _ = L.start_splits(gwords, tw, "true", seed, text, None)
    an = H.seg_mdl(collections.Counter(gwords), random.Random(f"587-{text}-seg-mdl-{seed}"))
    mdl_s = {g: norm(an[g]) for g in true_s}
    wrong = sorted(g for g in true_s if [u[1] for u in true_s[g]] != [u[1] for u in mdl_s[g]])
    n = round(share / 100 * len(wrong)); chosen = set(random.Random(f"645-{text}-{share}-d{draw}-s{seed}").sample(wrong, n))
    cur = {g: mdl_s[g] if g in chosen else true_s[g] for g in true_s}
    rnd = random.Random(f"587-{text}-{'true' if share == 0 else 'mdl'}-{seed}" if share in (0, 100) else f"645-{text}-{share}-d{draw}-s{seed}-solve")
    s, K, toks, seq = L.solve([cur[g] for g in gwords], lm, rnd)
    row = dict(text=text, share=share, draw=draw, seed=seed, word_types=len(cur), wrong_types=len(wrong), drawn_types=n, score=s,
               secs=round(time.time() - t0, 1), **L.score_round(gwords, tw, truth, cur, K, toks, seq, lm))
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)
    with open(path, "a") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{text} share {share} draw {draw} seed {seed}: acc {row['acc']:.3f} split {row['split_match']:.3f} drawn {n}/{len(wrong)} {row['secs']}s", file=sys.stderr, flush=True)
    return row


def load(od):
    by = {}
    for name in ("control.jsonl", "main.jsonl"):
        p = od / name
        if p.exists():
            for r in S.load(p): by[r["text"], r["share"], r["draw"], r["seed"]] = r
    return by


def run(todo, workers, od, name):
    have = load(od); todo = [c for c in todo if c not in have]; print(f"{len(todo)} to run", file=sys.stderr, flush=True)
    with ProcessPoolExecutor(workers, initializer=L.init, initargs=(H.ARGS, S.MOVES, S.RESTARTS)) as ex:
        for fut in as_completed([ex.submit(job, c + (str(od / f"{name}.jsonl"),)) for c in todo]): fut.result()


def control_verdict(od):
    by = load(od); old = {(r["text"], r["seed"]): r for r in S.load(RESULTS / "t587" / "solve.jsonl") if r["arm"] == "mdl"}
    ceil = {r["run"]: r for r in S.load(RESULTS / "t607" / "main.jsonl") if r["run"].startswith("t580_ceil_") and r["final"]}
    ok, lines = True, []
    for text in TEXTS:
        for s in SEEDS:
            r0, r1 = by.get((text, 0, 0, s)), by.get((text, 100, 0, s))
            if not r0 or not r1: ok = False; lines.append(f"{LABEL[text]}, seed {s}: missing"); continue
            m = old[text, s]; same = abs(r1["acc"] - m["acc"]) < 1e-9 and abs(r1["split_match"] - m["split_match"]) < 1e-9
            if text == "t580":
                c = ceil[f"t580_ceil_s{s}"]; good0 = abs(r0["acc"] - c["acc"]) <= CEIL_TOL
                lines.append(f"{LABEL[text]}, seed {s}: 0% reads {r0['acc']:.3f} (T607 type-level ceiling {c['acc']:.3f}, tolerance {CEIL_TOL}): {'pass' if good0 else 'FAIL'}")
                lines.append(f"{LABEL[text]}, seed {s}: 100% reads {r1['acc']:.3f} at split match {r1['split_match']:.3f} (T587 mdl {m['acc']:.3f} at {m['split_match']:.3f}): {'pass' if same else 'FAIL'}")
                ok &= good0 and same
            else:
                lines.append(f"{LABEL[text]}, seed {s}: 0% reads {r0['acc']:.3f} at split match {r0['split_match']:.3f}; 100% reads {r1['acc']:.3f} at {r1['split_match']:.3f} (T587 mdl {m['acc']:.3f} at {m['split_match']:.3f}): {'match' if same else 'DIFFERS (shown, not gating)'}")
    return ok, lines


def med(xs):
    return statistics.median(list(xs))


def curve(by, text):
    return [(sh, med(r["split_match"] for k, r in by.items() if k[0] == text and k[1] == sh), med(r["acc"] for k, r in by.items() if k[0] == text and k[1] == sh))
            for sh in SHARES if any(k[0] == text and k[1] == sh for k in by)]


def break_point(pts):
    """Lowest median split match whose median accuracy is at least .60, interpolated to the neighbor with the next lower split match."""
    ok = [i for i, p in enumerate(pts) if p[2] >= BREAK_AT]
    if not ok: return None
    i = min(ok, key=lambda i: pts[i][1])
    if i + 1 >= len(pts) or pts[i + 1][2] >= BREAK_AT: return pts[i][1]
    (_, s0, a0), (_, s1, a1) = pts[i], pts[i + 1]
    return s0 + (BREAK_AT - a0) * (s1 - s0) / (a1 - a0)


def report(od):
    by = load(od); ok, clines = control_verdict(od)
    md = ["# T645: how many wrong word splits can the solver stand?\n",
          f"Solver: T347 Rust, {S.RESTARTS} restarts x {S.MOVES:,} moves, units seen {S.MINCOUNT}+ times, letter model order {S.ORDER}, Latin Bible model, init noise {os.environ.get('VOYNICH_INIT_NOISE')}. Plan: `plan.md`. The Voynich was not read.\n",
          "Every word type starts at its true split; a share of the types mdl splits differently takes mdl's split. One solve, no re-splitting. Accuracy: letters right in correctly split words over all true letters. Split match: word tokens split as the cipher did.\n",
          "## Controls\n"] + [f"- {ln}" for ln in clines] + [""]
    bp = {}
    md += ["## Medians by share of wrong types given mdl's split\n", "| Text | Share | Cells | Median split match | Median accuracy | Cells reading .60 or more |", "|---|---:|---:|---:|---:|---:|"]
    for text in TEXTS:
        pts = curve(by, text); bp[text] = break_point(pts)
        for sh, sm, a in pts: n = [r["acc"] for k, r in by.items() if k[0] == text and k[1] == sh]; md.append(f"| {LABEL[text]} | {sh}% | {len(n)} | {sm:.3f} | {a:.3f} | {sum(x >= BREAK_AT for x in n)} |")
    md += ["\n## Break point\n", "Lowest median token split match whose median accuracy is at least .60, interpolated linearly between neighboring shares.\n", "| Text | Break point (split match) |", "|---|---:|"]
    for text in TEXTS: md.append(f"| {LABEL[text]} | {'none: no share reads .60' if bp[text] is None else f'{bp[text]:.3f}'} |")
    b = bp["t580"]
    verd = "undecided (no break point)" if b is None else "worth building" if b <= WORTH else "not worth building" if b > NOT_WORTH else "undecided"
    md += ["\n## Verdict (the rule fixed in plan.md)\n", "| Break point on T580 | Verdict |", "|---|---|", f"| <= {WORTH} | a better splitter is worth building |", f"| > {NOT_WORTH} | not worth building |", "| otherwise | undecided |",
           f"\nT580 break point {'none' if b is None else f'{b:.3f}'}: **{verd}**.\n", "## Every cell\n",
           "| Text | Share | Draw | Seed | Types given mdl's split | Wrong types | Split match | Accuracy |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k in sorted(by, key=lambda k: (TEXTS.index(k[0]),) + k[1:]):
        r = by[k]; md.append(f"| {LABEL[k[0]]} | {k[1]}% | {k[2]} | {k[3]} | {r['drawn_types']} | {r['wrong_types']} | {r['split_match']:.3f} | {r['acc']:.3f} |")
    (od / "t645.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    (od / "summary.json").write_text(json.dumps(dict(verdict=verd, break_point=bp, controls_ok=ok, curves={t: curve(by, t) for t in TEXTS}), indent=1) + "\n")


if __name__ == "__main__":
    repo, bib, dl, od, workers, ph = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve(), int(sys.argv[6]), sys.argv[7]
    S.MOVES = int(sys.argv[8]) if len(sys.argv) > 8 else 1000000
    S.RESTARTS = int(sys.argv[9]) if len(sys.argv) > 9 else 128
    H.ARGS = (repo, bib, dl); O.ARGS = H.ARGS; od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    assert S.RUST, "set VOYNICH_ANNEAL"
    if ph == "control":
        run(cells((0, 100)), workers, od, "control"); ok, lines = control_verdict(od); (od / "control.md").write_text("\n".join(f"- {ln}" for ln in lines) + "\n")
        print("\n".join(lines)); sys.exit(0 if ok else 3)
    elif ph == "main":
        ok, lines = control_verdict(od)
        if not ok: print("stop: a control failed\n" + "\n".join(lines), file=sys.stderr); sys.exit(3)
        run(cells(SHARES), workers, od, "main")
    else: report(od)
