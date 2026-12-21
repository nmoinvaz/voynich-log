"""T351: solve glyph-chunk ciphers, where each glyph group learned by pair merges is one plaintext letter.
Control: held-out Bible letters enciphered chunk by chunk as in T350 positional mode (homophone picked by its Voynich count at that
word position), grouped into words by the Voynich's chunks-per-word sequence and laid out on the Voynich pages; solved with the T347
solver on chunk ids. A (merges, language) pair is solvable if >= 60% of letters come back. Solvable pairs are then solved on Voynich A
and B (chunks learned per layout), in real order and with words shuffled within each page; share = Voynich gain / control gain.
Phase voynich-rev (T399): the same Voynich solve with each word's chunks in reverse order, as if each plaintext word had been written
backwards before enciphering; it reads control.jsonl from OUTDIR (copy T351's) and writes voynich.jsonl there. Phase voynich-mirror
(T400): each word's glyphs reversed before chunks are learned, as if the enciphered word had been written backwards. Phases naibbe
(T415) and timm (T416) solve texts of known nature the same way: the Naibbe verbose cipher of Pliny's Latin (a positive check that
the solver can read a verbose cipher) and Timm's generator output (no language: a false-alarm check), first 23,000 words in
250-word pages, layout N. Env T351_MERGES (default 100,200) sets the merge counts (T417: 400,800,1600).
Usage: t351_chunk_solve.py REPO BIBLES WORK DL OUTDIR WORKERS [control|voynich|voynich-rev|voynich-mirror|naibbe|timm|report] [MOVES [RESTARTS]]"""
import collections, json, os, random, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t347_design_sweep as S  # noqa: E402
from t346_decode import LM, bible_letters  # noqa: E402
from t350_chunk_premise import bpe, segment  # noqa: E402

T = S.T
MERGES = tuple(int(x) for x in os.environ.get("T351_MERGES", "100,200").split(","))
SOLVABLE, SEED, ARGS = .60, 351, None


def layout_pages(repo, layout):
    P = T.build(T.zl_lines(repo), layout, T.headers(repo)); by = collections.defaultdict(list)
    for p in P: by[p["page"]] += [tuple(w) for l in p["lines"] for w in l]
    return list(by.values())


def text_pages(repo, kind, n=23000, per=250):
    p = repo / ("voynich_20261028/controls/generated/naibbe_ciphertext.txt" if kind == "naibbe" else "voynich_phase6/data/timm_generated_text.txt")
    ws = [tuple(re.findall(r"cth|ckh|cph|cfh|ch|sh|[a-z]", w)) for l in open(p) if not l.startswith("#") for w in l.split() if w.isalpha()][:n]
    return [ws[i:i + per] for i in range(0, len(ws), per)]


def chunk_pages(pages, m):
    """Pages of words as chunk tuples, merges learned on the layout's own words."""
    mg = bpe([w for pg in pages for w in pg], m)
    return [[segment(w, mg) for w in pg] for pg in pages]


def control(cp, plain, lm, rnd):
    """T350 positional control on the layout's own chunks: returns pages of words as chunk tuples, and the true letter per chunk."""
    segs = [s for pg in cp for s in pg]; A = lm.A; ix = {c: i for i, c in enumerate(lm.al)}
    cc = collections.Counter(ch for s in segs for ch in s); chunks = sorted(cc); rnd.shuffle(chunks); key = {}
    for c, ch in zip(range(A), chunks): key[ch] = c
    for ch in chunks[A:]: key[ch] = rnd.choices(range(A), lm.freq)[0]
    by = collections.defaultdict(list)
    for ch, c in key.items(): by[c].append(ch)
    pos = collections.defaultdict(collections.Counter)
    for s in segs:
        for k, ch in enumerate(s): pos[(min(k, 3), k == len(s) - 1)][ch] += 1
    out, truth, i = [], [], 0
    for pg in cp:
        op = []
        for s in pg:
            if i + len(s) > len(plain): break
            w = []
            for k in range(len(s)):
                hs = by[ix[plain[i]]]; truth.append(plain[i]); i += 1
                wts = [pos[(min(k, 3), k == len(s) - 1)][h] for h in hs]
                if not any(wts): wts = [cc[h] for h in hs]
                w.append(rnd.choices(hs, wts)[0])
            op.append(tuple(w))
        if op: out.append(op)
    return out, truth


def shuffle_words(pages, rnd):
    out = []
    for pg in pages: pg = pg[:]; rnd.shuffle(pg); out.append(pg)
    return out


def stream(pages):
    toks = [ch for pg in pages for s in pg for ch in s]; c = collections.Counter(toks)
    tid = {t: i for i, t in enumerate(sorted((t for t in c if c[t] >= S.MINCOUNT), key=lambda t: (-c[t], t)))}
    return [tid.get(t, -1) for t in toks], len(tid)


def job(spec):
    kind, m, lang, layout = spec; repo, bib, dl = ARGS; mx.setup(str(repo), str(dl)); rnd = random.Random(f"{SEED}-{kind}-{m}-{lang}-{layout}")
    text = bible_letters(bib, lang, "tail"); lm = LM(text); pc = collections.Counter(zip(text, text[1:])); lm.pf = [pc[(x, y)] for x in lm.al for y in lm.al]
    lp = text_pages(repo, kind) if kind in ("naibbe", "timm") else layout_pages(repo, layout)
    if kind == "voynich-mirror": lp = [[tuple(reversed(w)) for w in pg] for pg in lp]
    cp = chunk_pages(lp, m); truth = None
    if kind == "control": cp, truth = control(cp, bible_letters(bib, lang, "head"), lm, rnd)
    if kind == "voynich-rev": cp = [[tuple(reversed(s)) for s in pg] for pg in cp]
    out = {}
    for order, pg in (("real", cp), ("shuffled", shuffle_words(cp, rnd))):
        seq, nt = stream(pg); s, K, _ = S.solve(seq, [-1] * len(seq), lm, rnd, False)
        L = [K[t] if t >= 0 else -1 for t in seq]
        out[order] = dict(score=s, types=nt, known=sum(t >= 0 for t in seq) / len(seq), text="".join(lm.al[x] if x >= 0 else "." for x in L[:400]))
        if order == "real" and truth: out["acc"] = sum(1 for x, y in zip(L, truth) if x >= 0 and lm.al[x] == y) / max(sum(x >= 0 for x in L), 1)
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)
    return dict(kind=kind, merges=m, lang=lang, layout=layout, gain=out["real"]["score"] - out["shuffled"]["score"], **out)


def init(args, moves, restarts):
    global ARGS
    ARGS = args; S.init(args, moves, restarts)


def run(specs, workers, path):
    done = set()
    if path.exists():
        for line in path.read_text().splitlines(): r = json.loads(line); done.add((r["kind"], r["merges"], r["lang"], r["layout"]))
    todo = [s for s in specs if tuple(s) not in done]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(ARGS, S.MOVES, S.RESTARTS)) as ex, open(path, "a") as f:
        for r in ex.map(job, todo):
            f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            print(f"{r['kind']} {r['merges']} {r['lang']} {r['layout']}: gain {r['gain']:+.4f}" + (f" acc {r['acc']:.3f}" if "acc" in r else ""), file=sys.stderr, flush=True)


def report(od):
    ctl = {(r["merges"], r["lang"]): r for r in S.load(od / "control.jsonl")}; vo = S.load(od / "voynich.jsonl")
    sh = lambda r: r["gain"] / max(ctl[(r["merges"], r["lang"])]["gain"], 1e-9)
    nsolv = sum(r["acc"] >= SOLVABLE for r in ctl.values())
    md = ["## T351: glyph chunks as letters, solved with controls\n",
          f"Chunks: pair merges learned per layout ({', '.join(map(str, MERGES))} merges). Solver: T347 (Rust), {S.RESTARTS} restarts x {S.MOVES:,} moves, "
          f"trigram letter model, chunks seen {S.MINCOUNT}+ times. Control: T350 positional mode on layout B. Solvable: >= {SOLVABLE:.0%} of letters.\n",
          "### Controls: letters recovered\n", "| Language | " + " | ".join(f"{m} merges" for m in MERGES) + " |", "|---|" + "---:|" * len(MERGES)]
    for lg in S.LANGS: md.append(f"| {lg} | " + " | ".join(f"{ctl[(m, lg)]['acc']:.0%}" if (m, lg) in ctl else "" for m in MERGES) + " |")
    md += ["\n### Voynich: gain (real order minus words shuffled within page) as a share of the control's gain, solvable pairs only\n",
           "| Layout | Merges | Language | Gain | Control gain | Share | Decoded start |", "|---|---:|---|---:|---:|---:|---|"]
    for r in sorted(vo, key=lambda r: -sh(r)):
        c = ctl[(r["merges"], r["lang"])]
        md.append(f"| {r['layout']} | {r['merges']} | {r['lang']} | {r['gain']:+.4f} | {c['gain']:+.4f} | {sh(r):.2f} | `{r['real']['text'][:60]}` |")
    if not nsolv: verdict = "control-failed: no control is solvable"
    elif vo:
        best = max(vo, key=sh); rival = max((sh(r) for r in vo if r is not best and r["layout"] == best["layout"] and r["merges"] == best["merges"]), default=float("-inf"))
        ok = sh(best) >= .5 and sh(best) - rival >= .2
        md.append(f"\n- Best: {best['layout']} {best['merges']} merges {best['lang']}, share {sh(best):.2f}; next language in that layout and setting {rival:.2f}.")
        verdict = ("candidate decode: inspect the text before any claim" if ok else
                   "refuted: no solvable pair reaches half its control's gain with a 0.2 lead" if nsolv >= 8 else "undecided: fewer than 8 solvable controls")
    else: verdict = "pending: Voynich phase not run"
    md.append(f"- Solvable controls: {nsolv} of {len(ctl)}. Rule: candidate if share >= 0.5 with a 0.2 lead over the next language; refuted if not and >= 8 "
              f"controls are solvable; undecided with fewer. Verdict: {verdict}\n")
    (od / "t351.md").write_text("\n".join(md)); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    S.MOVES = int(sys.argv[8]) if len(sys.argv) > 8 else S.MOVES
    S.RESTARTS = int(sys.argv[9]) if len(sys.argv) > 9 else 8
    ARGS = (repo, bib, dl); od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    if phase == "control": run([("control", m, lg, "B") for m in MERGES for lg in S.LANGS], workers, od / "control.jsonl")
    elif phase in ("voynich", "voynich-rev", "voynich-mirror"):
        ok = [(r["merges"], r["lang"]) for r in S.load(od / "control.jsonl") if r["acc"] >= SOLVABLE]
        run([(phase, m, lg, L) for m, lg in ok for L in "AB"], workers, od / "voynich.jsonl")
    elif phase in ("naibbe", "timm"):
        ok = [(r["merges"], r["lang"]) for r in S.load(od / "control.jsonl") if r["acc"] >= SOLVABLE]
        run([(phase, m, lg, "N") for m, lg in ok], workers, od / "voynich.jsonl")
    report(od)
