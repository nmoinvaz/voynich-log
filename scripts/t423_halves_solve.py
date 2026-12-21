"""T423: a blind word-halves solver for the Naibbe family, checked on Naibbe before it is run on the Voynich.
Scribe's process tested (Naibbe family): each plaintext letter is written as a whole word or as one half of a word, the half
drawn from one of several tables. T420 showed the T347 solver reads Naibbe when handed its true units; T351 learned the wrong
units (T415, T417). Here the units are learned blind, with no tables, by one of two segmenters:
- mdl: each word type is a whole-word unit or a prefix + suffix, chosen greedily to minimize the bits needed to write the
  corpus plus the unit list (Morfessor-style, at most two parts, role-labeled units), from a start where each word is split
  at a random point or kept whole with equal chance (a start of all whole words never splits).
- closer: each word split before its closing unit (STRUCTURE item 10: [ao]?i* then one of n r l m s g, or a final y);
  words that are only a closer are whole-word units.
Phase naibbe (positive control): each segmenter on the first 23,000 Naibbe words, Bible-Latin trigram model, 3 seeds.
Accuracy counts a letter only where the word's blind split matches the true one and the solved letter matches the plaintext
(j=i, v=u). The segmenter with the higher median is selected. If neither reaches .60, the pipeline cannot read the family
blind: the Voynich phases are not run and the verdict is control-failed.
Phase control: T351's homophonic control (Bible letters enciphered unit by unit, homophone chosen by its Voynich count at that
position) on the selected segmenter's Voynich B units; a language is solvable at >= 60% letters.
Phase voynich: Voynich A and B with the selected segmenter, each solvable language, real order vs words shuffled in page;
share = Voynich gain / control gain. Rule, fixed before running (T351's): candidate if a share >= .5 with a .2 lead over the
next language in that layout; refuted if none and >= 8 controls are solvable; undecided otherwise. Arabic is reported but
not decided on (T351's known artifact).
Phase timm (false-alarm check, T425): the selected segmenter on Timm's generated text (first 10,832 words, 250-word pages,
layout N), each solvable language; false alarm if a non-Arabic share >= .5 with a .2 lead, else no false alarm.
VOYNICH_ORDER sets the letter model's order: 3 (default) is the trigram, 4 or 5 use T347's back-off model, capped for large alphabets.
Usage: t423_halves_solve.py REPO BIBLES WORK DL OUTDIR WORKERS [naibbe|control|voynich|timm|report] [MOVES [RESTARTS]]"""
import collections, json, math, os, random, re, statistics, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t351_chunk_solve as C  # noqa: E402
import t420_naibbe_oracle as O  # noqa: E402

S, LM, bible_letters = C.S, C.LM, C.bible_letters
SEGMENTERS, NSEEDS, READ_BAR, SOLVABLE, SEED, ARGS = ("mdl", "closer"), 3, .60, .60, 423, None
CLOSER = re.compile(r"(?:[ao]?i*[nrlmsg]|y)$")
G = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def seg_mdl(freq, rnd, epochs=10):
    """freq: Counter of word types (glyph tuples). Returns word -> units, each unit (role, glyph string)."""
    V = len({g for w in freq for g in w}); lexbits = lambda u: (len(u[1]) + 1) * math.log2(V + 1) + 1
    c = collections.Counter(); an = {}
    for w, f in sorted(freq.items()):
        k = rnd.randrange(1, len(w)) if len(w) > 1 and rnd.random() < .5 else len(w)
        an[w] = (("W", "".join(w)),) if k == len(w) else (("P", "".join(w[:k])), ("S", "".join(w[k:])))
        for u in an[w]: c[u] += f
    N = sum(c.values()); xl = lambda x: x * math.log2(x) if x > 0 else 0.0
    order = list(freq)
    for _ in range(epochs):
        rnd.shuffle(order); moved = 0
        for w in order:
            f = freq[w]; old = an[w]
            for u in old: c[u] -= f
            N -= f * len(old)
            opts = [(("W", "".join(w)),)] + [(("P", "".join(w[:k])), ("S", "".join(w[k:]))) for k in range(1, len(w))]
            def delta(a):
                d = xl(N + f * len(a)) - xl(N)
                for u in a: d -= xl(c[u] + f) - xl(c[u]); d += lexbits(u) if c[u] == 0 else 0.0
                return d
            best = min(opts, key=delta); an[w] = best; moved += best != old
            for u in best: c[u] += f
            N += f * len(best)
        if not moved: break
    return an


def seg_closer(freq, rnd=None):
    an = {}
    for w in freq:
        s = "".join(w); m = CLOSER.search(s); k = m.start() if m else len(s)
        an[w] = (("W", s),) if k in (0, len(s)) else (("B", s[:k]), ("C", s[k:]))
    return an


def segment(pages, name, rnd):
    freq = collections.Counter(w for pg in pages for w in pg)
    an = (seg_mdl if name == "mdl" else seg_closer)(freq, rnd)
    return [[an[w] for w in pg] for pg in pages]


def naibbe_job(spec):
    seg, seed = spec; repo, bib, dl = ARGS; mx.setup(str(repo), str(dl)); rnd = random.Random(f"{SEED}-{seg}-{seed}")
    tpages, truth, _, _ = O.parse(repo)
    glyph_pages = [[tuple(G.findall("".join(u[1] for u in w))) for w in pg] for pg in tpages]
    bp = segment(glyph_pages, seg, rnd)
    lm = O.lm_from(bible_letters(bib, "Latin", "tail"))
    tt, it = [], iter(truth)
    for tpg, bpg in zip(tpages, bp):
        for tw, bw in zip(tpg, bpg):
            ys = [next(it) for _ in tw]
            same = [u[1] for u in tw] == [u[1] for u in bw]
            tt += ys if same else [None] * len(bw)
    seq, nt = C.stream(bp); s, K, _ = S.solve(seq, [-1] * len(seq), lm, rnd, False)
    L = [K[t] if t >= 0 else -1 for t in seq]
    hit = sum(1 for x, y in zip(L, tt) if y is not None and x >= 0 and lm.al[x].translate(O.NORM) == y.translate(O.NORM))
    match = sum(1 for tpg, bpg in zip(tpages, bp) for tw, bw in zip(tpg, bpg) if [u[1] for u in tw] == [u[1] for u in bw])
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)
    return dict(kind="naibbe", seg=seg, seed=seed, order=getattr(lm, "order", 3), acc=hit / len(truth), split_match=match / sum(len(pg) for pg in tpages),
                types=nt, text="".join(lm.al[x] if x >= 0 else "." for x in L[:400]))


def job(spec):
    kind, seg, lang, layout = spec; repo, bib, dl = ARGS; mx.setup(str(repo), str(dl)); rnd = random.Random(f"{SEED}-{kind}-{seg}-{lang}-{layout}")
    lm = O.lm_from(bible_letters(bib, lang, "tail"))
    pages = C.text_pages(repo, "timm") if layout == "N" else C.layout_pages(repo, layout)
    cp = segment(pages, seg, random.Random(f"{SEED}-seg-{layout}")); truth = None
    if kind == "control": cp, truth = C.control(cp, bible_letters(bib, lang, "head"), lm, rnd)
    out = {}
    for order, pg in (("real", cp), ("shuffled", C.shuffle_words(cp, rnd))):
        seq, nt = C.stream(pg); s, K, _ = S.solve(seq, [-1] * len(seq), lm, rnd, False)
        L = [K[t] if t >= 0 else -1 for t in seq]
        out[order] = dict(score=s, types=nt, known=sum(t >= 0 for t in seq) / len(seq), text="".join(lm.al[x] if x >= 0 else "." for x in L[:400]))
        if order == "real" and truth: out["acc"] = sum(1 for x, y in zip(L, truth) if x >= 0 and lm.al[x] == y) / max(sum(x >= 0 for x in L), 1)
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)
    return dict(kind=kind, seg=seg, lang=lang, layout=layout, order=getattr(lm, "order", 3), gain=out["real"]["score"] - out["shuffled"]["score"], **out)


def init(args, moves, restarts):
    global ARGS
    ARGS = args; C.init(args, moves, restarts); O.ARGS = args


SHARD = os.environ.get("VOYNICH_SHARD")  # "i/n": run every n-th pending job from the i-th, to split a phase across machines
SPECULATE = os.environ.get("VOYNICH_SPECULATE") == "1"  # voynich, timm: run every language before the controls are known
LANGS = [x for x in os.environ.get("VOYNICH_LANGS", "").split(",") if x] or S.LANGS  # control, voynich, timm: only these languages
assert set(LANGS) <= set(S.LANGS), LANGS


def run(fn, specs, key, workers, path):
    done = {key(r) for r in S.load(path)}
    todo = [s for s in specs if tuple(s) not in done]
    if SHARD: i, n = map(int, SHARD.split("/")); todo = todo[i::n]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(ARGS, S.MOVES, S.RESTARTS)) as ex, open(path, "a") as f:
        for r in ex.map(fn, todo):
            f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            print(" ".join(str(r.get(k)) for k in ("kind", "seg", "seed", "lang", "layout")) + f": acc {r.get('acc', float('nan')):.3f}"
                  + (f" gain {r['gain']:+.4f}" if "gain" in r else ""), file=sys.stderr, flush=True)


def selected(od):
    by = collections.defaultdict(list)
    for r in S.load(od / "naibbe.jsonl"): by[r["seg"]].append(r["acc"])
    med = {k: statistics.median(v) for k, v in by.items()}
    best = max(med, key=med.get) if med else None
    return best, med


def report(od):
    best, med = selected(od); nb = S.load(od / "naibbe.jsonl")
    md = ["## T423: blind word halves, Naibbe first, then the Voynich\n",
          f"Solver: T347 (Rust), {S.RESTARTS} restarts x {S.MOVES:,} moves, units seen {S.MINCOUNT}+ times, letter model order {S.ORDER}.\n",
          "### Naibbe (positive control, Bible-Latin model)\n", "| Segmenter | Seeds | Accuracy, median (min-max) | Words split as the cipher did | Unit types | Text (seed 0) |",
          "|---|---:|---|---:|---:|---|"]
    for sg in SEGMENTERS:
        rs = [r for r in nb if r["seg"] == sg]
        if not rs: continue
        a = [r["acc"] for r in rs]; r0 = min(rs, key=lambda r: r["seed"])
        md.append(f"| {sg} | {len(a)} | {med[sg]:.3f} ({min(a):.3f}-{max(a):.3f}) | {r0['split_match']:.3f} | {r0['types']} | `{r0['text'][:60]}` |")
    if not med or med[best] < READ_BAR:
        verdict = f"control-failed: no blind segmenter reads Naibbe (best {best} {med.get(best, 0):.3f} < {READ_BAR}); the Voynich was not scored"
        md.append(f"\nVerdict: {verdict}\n"); (od / "t423.md").write_text("\n".join(md)); print("\n".join(md)); return
    md.append(f"\nSelected segmenter: {best} (median {med[best]:.3f} >= {READ_BAR}).\n")
    ctl = {r["lang"]: r for r in S.load(od / "control.jsonl")}; vo = S.load(od / "voynich.jsonl")
    md += ["### Controls: letters recovered (layout B units)\n", "| Language | Accuracy |", "|---|---:|"] + [f"| {k} | {r['acc']:.0%} |" for k, r in ctl.items()]
    sh = lambda r: r["gain"] / max(ctl[r["lang"]]["gain"], 1e-9)
    nsolv = sum(r["acc"] >= SOLVABLE for r in ctl.values()); cand = []
    if vo:
        md += ["\n### Voynich\n", "| Layout | Language | Gain | Control gain | Share | Text |", "|---|---|---:|---:|---:|---|"]
        for r in sorted(vo, key=lambda r: -sh(r)):
            md.append(f"| {r['layout']} | {r['lang']} | {r['gain']:+.4f} | {ctl[r['lang']]['gain']:+.4f} | {sh(r):.2f} | `{r['real']['text'][:60]}` |")
        for lay in "AB":
            rs = sorted((r for r in vo if r["layout"] == lay and r["lang"] != "Arabic"), key=sh, reverse=True)
            if rs and sh(rs[0]) >= .5 and (len(rs) == 1 or sh(rs[0]) - sh(rs[1]) >= .2): cand.append(f"{lay} {rs[0]['lang']} {sh(rs[0]):.2f}")
        verdict = ("candidate: " + ", ".join(cand)) if cand else ("refuted: no language reaches half its control's gain with a .2 lead" if nsolv >= 8 else "undecided: fewer than 8 solvable controls")
        md.append(f"\n- Solvable controls: {nsolv} of {len(ctl)}. Verdict: {verdict}\n")
    else:
        md.append(f"\n- Solvable controls: {nsolv} of {len(ctl)}. The Voynich was not scored in this run.\n")
    tm = S.load(od / "timm.jsonl")
    if tm:
        md += ["### Timm's generated text (false-alarm check)\n", "| Language | Gain | Share | Text |", "|---|---:|---:|---|"]
        md += [f"| {r['lang']} | {r['gain']:+.4f} | {sh(r):.2f} | `{r['real']['text'][:60]}` |" for r in sorted(tm, key=lambda r: -sh(r))]
        rs = sorted((r for r in tm if r["lang"] != "Arabic"), key=sh, reverse=True)
        fa = bool(rs) and sh(rs[0]) >= .5 and (len(rs) == 1 or sh(rs[0]) - sh(rs[1]) >= .2)
        md.append(f"\n- Timm verdict: {'false alarm: ' + rs[0]['lang'] if fa else 'no false alarm'} (best non-Arabic {rs[0]['lang'] if rs else '-'} {sh(rs[0]) if rs else 0:.2f})\n")
    (od / "t423.md").write_text("\n".join(md)); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    S.MOVES = int(sys.argv[8]) if len(sys.argv) > 8 else S.MOVES
    S.RESTARTS = int(sys.argv[9]) if len(sys.argv) > 9 else 8
    ARGS = (repo, bib, dl); O.ARGS = ARGS; od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    if phase == "naibbe":
        run(naibbe_job, [(sg, k) for sg in SEGMENTERS for k in range(NSEEDS)],
            lambda r: (r["seg"], r["seed"]), workers, od / "naibbe.jsonl")
    elif phase in ("control", "voynich", "timm"):
        best, med = selected(od)
        if not med or med[best] < READ_BAR: print(f"stop: no segmenter reads Naibbe ({med})", file=sys.stderr)
        elif phase == "control": run(job, [("control", best, lg, "B") for lg in LANGS], lambda r: (r["kind"], r["seg"], r["lang"], r["layout"]), workers, od / "control.jsonl")
        else:
            ok = list(LANGS) if SPECULATE else [r["lang"] for r in S.load(od / "control.jsonl") if r["acc"] >= SOLVABLE]
            specs = [("timm", best, lg, "N") for lg in ok] if phase == "timm" else [("voynich", best, lg, L) for lg in ok for L in "AB"]
            run(job, specs, lambda r: (r["kind"], r["seg"], r["lang"], r["layout"]), workers, od / f"{phase}.jsonl")
    if not SPECULATE: report(od)
