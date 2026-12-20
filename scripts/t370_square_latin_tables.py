"""T370: the square table in Latin with three fresh control tables. T362 and T366 could not read their one Latin control table, but a
smoke run read another at 86%; the solver's reach in Latin is judged on three new tables. Each solve = PARTS independent parts, best kept
(as T366). If >= 2 of 3 tables are readable (>= 60% of letters), Voynich A and B are solved in Latin, real order and words shuffled within
page. Share = Voynich gain / mean gain of the readable tables; fit gap = mean best real score of the readable tables - Voynich best real.
Also used for other languages (T372): the 12th argument names the language; its tables are seeded 372-<language>-table-<key>.
Usage: t370_square_latin_tables.py REPO BIBLES WORK DL OUTDIR WORKERS [control|voynich|report] [MOVES [RESTARTS [PARTS [LANGUAGE]]]]"""
import collections, json, random, statistics, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t362_square as Q  # noqa: E402
from t346_decode import bible_letters  # noqa: E402

S = Q.S
LANG, TABLES, PARTS, SOLVABLE, FIT, ARGS, CACHE = "Latin", ("a", "b", "c"), 8, .60, .30, None, {}


def setup(key):
    if key not in CACHE:
        repo, bib, dl = ARGS; text = bible_letters(bib, LANG, "tail"); lm = S.NLM(text, Q.ORDER); pc = collections.Counter(zip(text, text[1:]))
        lm.pf = [pc[(x, y)] for x in lm.al for y in lm.al]; layout = "B" if key in TABLES else key; units = Q.layout_units(repo, layout); truth = None
        if key in TABLES:
            rnd = random.Random(f"370-table-{key}" if LANG == "Latin" else f"372-{LANG}-table-{key}"); _, rows, cols, _, cp, cs = Q.symbols(units)
            tab = Q.code_table(lm, rows, cols, cp, cs, rnd); units, truth, _ = Q.coded(units, bible_letters(bib, LANG, "head"), lm, tab, rnd, False)
        sp, rows, cols, _, _, _ = Q.symbols(units); shuf = Q.shuffled_units(units, random.Random(f"370-shuffle-{key}"))
        CACHE[key] = (lm, units, shuf, sp, rows, cols, truth)
    return CACHE[key]


def job(spec):
    key, order, part = spec; repo, bib, dl = ARGS; mx.setup(str(repo), str(dl)); lm, units, shuf, sp, rows, cols, truth = setup(key)
    toks, words = Q.stream(units if order == "real" else shuf, sp, rows, cols); rnd = random.Random(f"370-{key}-{order}-{part}")
    s, K, _ = S.solve(toks, [-1] * len(toks), lm, rnd, False, None, None, Q.SIDES)
    out = dict(key=key, order=order, part=part, score=s, text="".join(lm.al[K[t]] if t >= 0 else "." for t in toks[:300]))
    if truth and order == "real":
        tl = [c for ch, n in zip(truth, words) for c in (ch if n == len(ch) else "?" * n)]
        out["acc"] = sum(1 for t, c in zip(toks, tl) if t >= 0 and lm.al[K[t]] == c) / max(sum(t >= 0 for t in toks), 1)
    return out


def init(args, moves, restarts, lang="Latin"):
    global ARGS, LANG
    ARGS, LANG = args, lang; S.init(args, moves, restarts)


def run(specs, workers, path):
    done = {(r["key"], r["order"], r["part"]) for r in S.load(path)}; todo = [s for s in specs if tuple(s) not in done]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(ARGS, S.MOVES, S.RESTARTS, LANG)) as ex, open(path, "a") as f:
        for r in ex.map(job, todo):
            f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            print(f"{r['key']} {r['order']} part {r['part']}: {r['score']:.4f}" + (f" acc {r['acc']:.3f}" if "acc" in r else ""), file=sys.stderr, flush=True)


def best(rows):
    b = {}
    for r in rows:
        k = (r["key"], r["order"])
        if k not in b or r["score"] > b[k]["score"]: b[k] = r
    return b


def readable(od):
    b = best(S.load(od / "control.jsonl")); return [t for t in TABLES if (t, "real") in b and b[(t, "real")]["acc"] >= SOLVABLE]


def report(od):
    bc, bv = best(S.load(od / "control.jsonl")), best(S.load(od / "voynich.jsonl")); ok = readable(od)
    md = [f"## {'T370' if LANG == 'Latin' else 'T372'}: square table in {LANG}, judged on three fresh control tables\n",
          f"T362 table and solver (two sides, order {Q.ORDER}); each solve = {PARTS} parts x {S.RESTARTS} restarts x {S.MOVES:,} moves, best part kept.\n",
          "| Table | Letters (best part) | Real | Shuffled | Gain | Decoded start |", "|---|---:|---:|---:|---:|---|"]
    for t in TABLES:
        r, s = bc.get((t, "real")), bc.get((t, "shuffled"))
        if r and s: md.append(f"| {t} | {r['acc']:.0%} | {r['score']:.3f} | {s['score']:.3f} | {r['score'] - s['score']:+.3f} | `{r['text'][:40]}` |")
    verdict = f"control-failed: {len(ok)} of 3 tables readable"
    if len(ok) >= 2:
        creal = statistics.mean(bc[(t, "real")]["score"] for t in ok); cgain = statistics.mean(bc[(t, "real")]["score"] - bc[(t, "shuffled")]["score"] for t in ok)
        md += ["\n| Layout | Voynich real | Fit gap | Gain | Share | Decoded start |", "|---|---:|---:|---:|---:|---|"]; cands = []
        for L in "AB":
            r, s = bv.get((L, "real")), bv.get((L, "shuffled"))
            if not (r and s): continue
            gap, gain = creal - r["score"], r["score"] - s["score"]; share = gain / cgain if cgain > Q.MINGAIN else None
            if share is not None and share >= .5 and gap <= FIT: cands.append(L)
            md.append(f"| {L} | {r['score']:.3f} | {gap:.3f} | {gain:+.3f} | {'none' if share is None else f'{share:.2f}'} | `{r['text'][:50]}` |")
        verdict = (f"candidate: {LANG} {', '.join(cands)}; inspect before any claim" if cands else
                   f"refuted: no layout reads as {LANG} near the controls' fit with share >= 0.5") if bv else "pending: Voynich phase not run"
    md += ["", f"- Rule, fixed before the run: control-failed if fewer than 2 of 3 tables read >= {SOLVABLE:.0%}; candidate if a layout reaches share >= 0.5 "
           f"(mean control gain > {Q.MINGAIN}) and its best real score is within {FIT} per letter of the readable tables' mean; else refuted.", f"- Verdict: {verdict}\n"]
    (od / ("t370.md" if LANG == "Latin" else f"t372_{LANG}.md")).write_text("\n".join(md)); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    S.MOVES = int(sys.argv[8]) if len(sys.argv) > 8 else 8_000_000
    S.RESTARTS = int(sys.argv[9]) if len(sys.argv) > 9 else 4
    PARTS = int(sys.argv[10]) if len(sys.argv) > 10 else PARTS
    LANG = sys.argv[11] if len(sys.argv) > 11 else LANG
    ARGS = (repo, bib, dl); od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    if phase == "control": run([(t, o, p) for t in TABLES for o in ("real", "shuffled") for p in range(PARTS)], workers, od / "control.jsonl")
    elif phase == "voynich" and len(readable(od)) >= 2: run([(L, o, p) for L in "AB" for o in ("real", "shuffled") for p in range(PARTS)], workers, od / "voynich.jsonl")
    report(od)
