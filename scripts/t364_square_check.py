"""T364: does T362's flagged decode (a layout read as a language) repeat across independent solver runs? Five seeds solve the Voynich
layout in real order and with words shuffled within page; share = gain / the language's T362 control gain. The same five seeds solve that
language's T362 control text (real order) to show that runs agree when a true decode exists. Agreement = mean over seed pairs of the
share of known tokens given the same letter.
Usage: t364_square_check.py REPO BIBLES WORK DL T362DIR OUTDIR WORKERS LANG LAYOUT [MOVES [RESTARTS]]"""
import collections, itertools, json, os, random, statistics, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t362_square as Q  # noqa: E402
from t346_decode import bible_letters  # noqa: E402

S = Q.S
SEEDS, ARGS = (1, 2, 3, 4, 5), None


def job(spec):
    kind, lang, layout, g = spec; repo, bib, dl = ARGS; mx.setup(str(repo), str(dl))
    text = bible_letters(bib, lang, "tail"); lm = S.NLM(text, Q.ORDER); pc = collections.Counter(zip(text, text[1:])); lm.pf = [pc[(x, y)] for x in lm.al for y in lm.al]
    units = Q.layout_units(repo, layout); truth = None
    if kind == "control":  # the T362 control text, built with T362's own seed string
        rnd0 = random.Random(f"{Q.SEED}-control-{lang}-B"); _, rows, cols, _, cp, cs = Q.symbols(units)
        tab = Q.code_table(lm, rows, cols, cp, cs, rnd0); units, truth, _ = Q.coded(units, bible_letters(bib, lang, "head"), lm, tab, rnd0, False)
    sp, rows, cols, _, _, _ = Q.symbols(units); rnd = random.Random(f"364-{kind}-{lang}-{layout}-{g}"); out = dict(kind=kind, lang=lang, layout=layout, seed=g)
    orders = (("real", units),) if kind == "control" else (("real", units), ("shuffled", Q.shuffled_units(units, rnd)))
    for name, us in orders:
        toks, words = Q.stream(us, sp, rows, cols); s, K, _ = S.solve(toks, [-1] * len(toks), lm, rnd, False, None, None, Q.SIDES)
        out[name] = s
        if name == "real":
            out["key"] = K[:2 * Q.K]; out["counts"] = [toks.count(t) for t in range(2 * Q.K)]
            out["text"] = "".join(lm.al[K[t]] if t >= 0 else "." for t in toks[:200])
            if truth:
                tl = [c for ch, n in zip(truth, words) for c in (ch if n == len(ch) else "?" * n)]
                out["acc"] = sum(1 for t, c in zip(toks, tl) if t >= 0 and lm.al[K[t]] == c) / max(sum(t >= 0 for t in toks), 1)
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)
    return out


def init(args, moves, restarts):
    global ARGS
    ARGS = args; S.init(args, moves, restarts)


def agreement(rows):
    ps = []
    for a, b in itertools.combinations(rows, 2):
        n = sum(a["counts"]); ps.append(sum(c for ka, kb, c in zip(a["key"], b["key"], a["counts"]) if ka == kb) / max(n, 1))
    return statistics.mean(ps)


if __name__ == "__main__":
    repo, bib, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve()
    t362, od, workers, lang, layout = Path(sys.argv[5]), Path(sys.argv[6]), int(sys.argv[7]), sys.argv[8], sys.argv[9]
    S.MOVES = int(sys.argv[10]) if len(sys.argv) > 10 else S.MOVES; S.RESTARTS = int(sys.argv[11]) if len(sys.argv) > 11 else 8
    ARGS = (repo, bib, dl); od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    cg = next(r["gain"] for r in S.load(t362 / "control.jsonl") if r["lang"] == lang)
    path = od / "runs.jsonl"; done = {(r["kind"], r["seed"]) for r in S.load(path)}
    specs = [(k, lang, layout, g) for k in ("control", "voynich") for g in SEEDS if (k, g) not in done]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(ARGS, S.MOVES, S.RESTARTS)) as ex, open(path, "a") as f:
        for r in ex.map(job, specs): f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush(); print(r["kind"], r["seed"], r.get("acc", ""), file=sys.stderr, flush=True)
    rows = S.load(path); ctl = [r for r in rows if r["kind"] == "control"]; vo = [r for r in rows if r["kind"] == "voynich"]
    for r in vo: r["share"] = (r["real"] - r["shuffled"]) / cg
    ca, va = agreement(ctl), agreement(vo); ok = ca >= .8; nsh = sum(r["share"] >= .5 for r in vo)
    md = [f"## T364: does T362's flag ({layout} read as {lang}) repeat across solver runs?\n",
          f"T362 solver (two sides, order {Q.ORDER}, {S.RESTARTS} restarts x {S.MOVES:,} moves), five seeds. Share = (real - shuffled) / the T362 {lang} control gain ({cg:+.4f}).\n",
          "| Run | Seed | Real score | Shuffled score | Share | Control letters | Decoded start |", "|---|---:|---:|---:|---:|---:|---|"]
    md += [f"| control | {r['seed']} | {r['real']:.3f} | | | {r['acc']:.0%} | `{r['text'][:50]}` |" for r in ctl]
    md += [f"| Voynich {layout} | {r['seed']} | {r['real']:.3f} | {r['shuffled']:.3f} | {r['share']:.2f} | | `{r['text'][:50]}` |" for r in vo]
    verdict = ("control-failed: runs on the control disagree, so agreement says nothing" if not ok else
               "candidate stands: inspect the text" if nsh >= 4 and va >= .8 else "refuted: the flag does not repeat across solver runs")
    md += ["", f"- Agreement between runs: control {ca:.2f}, Voynich {va:.2f}. Voynich runs with share >= 0.5: {nsh} of {len(vo)}.",
           "- Rule, fixed before the run: control-failed if control runs agree on < 80% of tokens; the flag stands if >= 4 of 5 Voynich runs reach "
           "share 0.5 and they agree on >= 80% of tokens; else refuted.", f"- Verdict: {verdict}\n"]
    (od / "t364.md").write_text("\n".join(md)); print("\n".join(md))
