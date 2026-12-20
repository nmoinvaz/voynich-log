"""T366: T362's square table in the four languages whose controls T362 could not read (Latin, Polish, Greek, Turkish), with a bigger
search split into independent parts: each solve runs PARTS times with its own seed and keeps the best score. Control texts are T362's
(same seed strings). A language is solvable if its best control part reads >= 60% of letters. Voynich A and B are then solved in real
order and with words shuffled within page (one shuffle per layout, shared by all parts).
Usage: t366_square_latin.py REPO BIBLES WORK DL OUTDIR WORKERS [control|voynich|report] [MOVES [RESTARTS [PARTS]]]"""
import collections, json, os, random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t362_square as Q  # noqa: E402
from t346_decode import bible_letters  # noqa: E402

S = Q.S
LANGS, PARTS, SOLVABLE, FIT, ARGS, CACHE = ("Latin", "Polish", "Greek", "Turkish"), 8, .60, .30, None, {}


def setup(kind, lang, layout):
    k = (kind, lang, layout)
    if k not in CACHE:
        repo, bib, dl = ARGS; text = bible_letters(bib, lang, "tail"); lm = S.NLM(text, Q.ORDER); pc = collections.Counter(zip(text, text[1:]))
        lm.pf = [pc[(x, y)] for x in lm.al for y in lm.al]; units = Q.layout_units(repo, layout); truth = None
        if kind == "control":
            rnd = random.Random(f"{Q.SEED}-control-{lang}-B"); _, rows, cols, _, cp, cs = Q.symbols(units)
            tab = Q.code_table(lm, rows, cols, cp, cs, rnd); units, truth, _ = Q.coded(units, bible_letters(bib, lang, "head"), lm, tab, rnd, False)
        sp, rows, cols, _, _, _ = Q.symbols(units); shuf = Q.shuffled_units(units, random.Random(f"366-shuffle-{kind}-{lang}-{layout}"))
        CACHE[k] = (lm, units, shuf, sp, rows, cols, truth)
    return CACHE[k]


def job(spec):
    kind, lang, layout, order, part = spec; repo, bib, dl = ARGS; mx.setup(str(repo), str(dl))
    lm, units, shuf, sp, rows, cols, truth = setup(kind, lang, layout)
    toks, words = Q.stream(units if order == "real" else shuf, sp, rows, cols); rnd = random.Random(f"366-{kind}-{lang}-{layout}-{order}-{part}")
    s, K, _ = S.solve(toks, [-1] * len(toks), lm, rnd, False, None, None, Q.SIDES)
    out = dict(kind=kind, lang=lang, layout=layout, order=order, part=part, score=s, text="".join(lm.al[K[t]] if t >= 0 else "." for t in toks[:300]))
    if truth and order == "real":
        tl = [c for ch, n in zip(truth, words) for c in (ch if n == len(ch) else "?" * n)]
        out["acc"] = sum(1 for t, c in zip(toks, tl) if t >= 0 and lm.al[K[t]] == c) / max(sum(t >= 0 for t in toks), 1)
    return out


def init(args, moves, restarts):
    global ARGS
    ARGS = args; S.init(args, moves, restarts)


def run(specs, workers, path):
    key = lambda r: (r["kind"], r["lang"], r["layout"], r["order"], r["part"])
    done = {key(r) for r in S.load(path)}; todo = [s for s in specs if tuple(s) not in done]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(ARGS, S.MOVES, S.RESTARTS)) as ex, open(path, "a") as f:
        for r in ex.map(job, todo):
            f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            print(f"{r['kind']} {r['lang']} {r['layout']} {r['order']} part {r['part']}: {r['score']:.4f}" + (f" acc {r['acc']:.3f}" if "acc" in r else ""), file=sys.stderr, flush=True)


def best(rows):
    """(kind, lang, layout, order) -> the best-scoring part."""
    b = {}
    for r in rows:
        k = (r["kind"], r["lang"], r["layout"], r["order"])
        if k not in b or r["score"] > b[k]["score"]: b[k] = r
    return b


def solvable(od):
    b = best(S.load(od / "control.jsonl"))
    return [lg for lg in LANGS if ("control", lg, "B", "real") in b and b[("control", lg, "B", "real")]["acc"] >= SOLVABLE]


def report(od):
    bc, bv = best(S.load(od / "control.jsonl")), best(S.load(od / "voynich.jsonl"))
    md = ["## T366: square table in Latin, Polish, Greek and Turkish with a split search\n",
          f"T362 table and solver (two sides, order {Q.ORDER}); each solve = {PARTS} independent parts x {S.RESTARTS} restarts x {S.MOVES:,} moves, best part kept. "
          f"Control texts are T362's. Solvable: best control part reads >= {SOLVABLE:.0%}.\n",
          "| Language | Control letters (best part) | Control real | Control shuffled | Control gain |", "|---|---:|---:|---:|---:|"]
    cg = {}
    for lg in LANGS:
        r, s = bc.get(("control", lg, "B", "real")), bc.get(("control", lg, "B", "shuffled"))
        if r and s: cg[lg] = (r["score"], r["score"] - s["score"]); md.append(f"| {lg} | {r['acc']:.0%} | {r['score']:.3f} | {s['score']:.3f} | {r['score'] - s['score']:+.3f} |")
    ok = [lg for lg in LANGS if bc.get(("control", lg, "B", "real"), {}).get("acc", 0) >= SOLVABLE]
    md += ["\n| Layout | Language | Voynich real | Fit gap to control | Gain | Share | Decoded start |", "|---|---|---:|---:|---:|---:|---|"]; cands = []
    for lg in ok:
        for L in "AB":
            r, s = bv.get(("voynich", lg, L, "real")), bv.get(("voynich", lg, L, "shuffled"))
            if not (r and s): continue
            gap, gain = cg[lg][0] - r["score"], r["score"] - s["score"]; share = gain / cg[lg][1] if cg[lg][1] > Q.MINGAIN else None
            if share is not None and share >= .5 and gap <= FIT: cands.append(f"{L} {lg}")
            md.append(f"| {L} | {lg} | {r['score']:.3f} | {gap:.3f} | {gain:+.3f} | {'none' if share is None else f'{share:.2f}'} | `{r['text'][:50]}` |")
    verdict = ("control-failed: no control is readable" if not ok else f"candidate: {', '.join(cands)}; inspect before any claim" if cands
               else "refuted: no readable language gives a Voynich decode near its control's fit with share >= 0.5")
    md += ["", f"- Rule, fixed before the run: control-failed if no control reaches {SOLVABLE:.0%}; candidate if a Voynich layout reaches share >= 0.5 "
           f"(control gain > {Q.MINGAIN}) and its best real score is within {FIT} per letter of the control's; else refuted.", f"- Verdict: {verdict}\n"]
    (od / "t366.md").write_text("\n".join(md)); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    S.MOVES = int(sys.argv[8]) if len(sys.argv) > 8 else 8_000_000
    S.RESTARTS = int(sys.argv[9]) if len(sys.argv) > 9 else 4
    PARTS = int(sys.argv[10]) if len(sys.argv) > 10 else PARTS
    ARGS = (repo, bib, dl); od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    if phase == "control": run([("control", lg, "B", o, p) for lg in LANGS for o in ("real", "shuffled") for p in range(PARTS)], workers, od / "control.jsonl")
    elif phase == "voynich": run([("voynich", lg, L, o, p) for lg in solvable(od) for L in "AB" for o in ("real", "shuffled") for p in range(PARTS)], workers, od / "voynich.jsonl")
    report(od)
