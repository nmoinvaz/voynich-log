"""T361: mixed-length words. A Voynich word of 1-3 glyphs stands for one plaintext letter, a longer word for two (a letter pair). Controls code
each language's held-out Bible text this way, slot by slot following the Voynich B word-length sequence and laid out like Voynich B (T347
cipher: homophones by count, first glyph steered by the previous word's end). Solved with the T347 Rust solver, short words as one-letter
groups and long words as two-letter groups. Solvable if >= 60% of letters come back; solvable pairs are then solved on Voynich A and B.
Usage: t361_mixed_length.py REPO BIBLES WORK DL OUTDIR WORKERS [control|voynich|report] [MOVES [RESTARTS]]"""
import collections, json, os, random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t347_design_sweep as S  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from scorecard import skeleton, structure  # noqa: E402
from t346_decode import LM, bible_letters  # noqa: E402

T = S.T
SHORT, SOLVABLE, SEED, ARGS = 3, .60, 361, None


def short(w): return len(w) <= SHORT


def cipher(lm, plain, V, rnd):
    words = [w for pg in V for para in pg for ln in para for w in ln]; ratio = edge_ratio(V); sk = skeleton(V)
    units, i = [], 0
    for w in words:
        k = 1 if short(w) else 2
        if i + k > len(plain): break
        units.append(plain[i:i + k]); i += k
    tc = collections.Counter(words); grp, key = {}, {}
    for kind in (1, 2):
        toks = sorted(w for w in tc if (len(w) <= SHORT) == (kind == 1)); rnd.shuffle(toks)
        uc = collections.Counter(u for u in units if len(u) == kind); un = sorted(uc, key=lambda u: (-uc[u], u))
        for u, t in zip(un, toks): key[t] = u
        for t in toks[len(un):]: key[t] = rnd.choices(un, [uc[u] for u in un])[0]
        by = collections.defaultdict(list)
        for t in toks: by[key[t]].append(t)
        for n, u in enumerate(un):
            src = by[u] or by[un[n % len(toks)]]; g = collections.defaultdict(list)
            for t in src: g[t[0]].append((t, tc[t]))
            grp[u] = {h: (sum(c for _, c in v), [t for t, _ in v], [c for _, c in v]) for h, v in g.items()}

    def pick(u, prev):
        hs = list(grp[u]); h = rnd.choices(hs, [grp[u][x][0] * (ratio(prev, x) if prev is not None else 1) for x in hs])[0]
        return rnd.choices(grp[u][h][1], grp[u][h][2])[0]
    pages, j, truth = [], 0, []
    for pg in sk:
        lp = []
        for nw, wd in pg:
            line, cl = [], 0
            for _ in range(nw):
                if j >= len(units): break
                u = units[j]; w = pick(u, line[-1][-1] if line else None)
                if line and cl + len(w) > wd: lp.append(line); line, cl = [], 0; w = pick(u, None)
                line.append(w); cl += len(w); truth += list(u); j += 1
            if line: lp.append(line)
        if lp: pages.append(lp)
    return pages, truth


def stream(pages):
    """Solver ids: a short type gets one id, a long type two; unknown (rare) tokens keep their width as -1s."""
    tk = [w for pg in pages for ln in pg for w in ln]; c = collections.Counter(tk)
    known = sorted((w for w in c if c[w] >= S.MINCOUNT), key=lambda w: (-c[w], w)); sid, groups = {}, []
    for w in known:
        ids = list(range(sum(len(g) for g in groups), sum(len(g) for g in groups) + (1 if short(w) else 2))); sid[w] = ids; groups.append(ids)
    seq = []
    for w in tk: seq += sid.get(w, [-1] * (1 if short(w) else 2))
    return seq, groups, len(known)


def job(spec):
    kind, lang, layout = spec; repo, bib, dl = ARGS; mx.setup(str(repo), str(dl)); rnd = random.Random(f"{SEED}-{kind}-{lang}-{layout}")
    text = bible_letters(bib, lang, "tail"); o = S.ORDER
    while o > 3 and len(set(text)) ** o > 3e7: o -= 1
    lm = S.NLM(text, o) if o > 3 else LM(text); pc = collections.Counter(zip(text, text[1:])); lm.pf = [pc[(x, y)] for x in lm.al for y in lm.al]
    if kind == "control":
        V = structure("B"); n = sum(1 for pg in V for para in pg for ln in para for w in ln)
        pages, truth = cipher(lm, bible_letters(bib, lang, "head")[:2 * n], V, rnd)
    else:
        P = T.build(T.zl_lines(repo), layout, T.headers(repo)); by = collections.defaultdict(list)
        for p in P: by[p["page"]] += [[tuple(w) for w in l] for l in p["lines"]]
        pages, truth = list(by.values()), None
    out = {}
    for order, pg in (("real", pages), ("shuffled", S.shuffle_pages(pages, rnd))):
        seq, groups, nt = stream(pg); s, K, _ = S.solve(seq, [-1] * len(seq), lm, rnd, False, groups)
        L = [K[t] if t >= 0 else -1 for t in seq]
        out[order] = dict(score=s, types=nt, known=sum(t >= 0 for t in seq) / len(seq), text="".join(lm.al[x] if x >= 0 else "." for x in L[:400]))
        if order == "real" and truth: out["acc"] = sum(1 for x, y in zip(L, truth) if x >= 0 and lm.al[x] == y) / max(sum(x >= 0 for x in L), 1)
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)
    return dict(kind=kind, lang=lang, layout=layout, order=getattr(lm, "order", 3), gain=out["real"]["score"] - out["shuffled"]["score"], **out)


def init(args, moves, restarts):
    global ARGS
    ARGS = args; S.init(args, moves, restarts)


def run(specs, workers, path):
    done = {(r["kind"], r["lang"], r["layout"]) for r in S.load(path)}; todo = [s for s in specs if tuple(s) not in done]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(ARGS, S.MOVES, S.RESTARTS)) as ex, open(path, "a") as f:
        for r in ex.map(job, todo):
            f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            print(f"{r['kind']} {r['lang']} {r['layout']}: gain {r['gain']:+.4f}" + (f" acc {r['acc']:.3f}" if "acc" in r else ""), file=sys.stderr, flush=True)


def report(od):
    ctl = {r["lang"]: r for r in S.load(od / "control.jsonl")}; vo = S.load(od / "voynich.jsonl"); ns = sum(r["acc"] >= SOLVABLE for r in ctl.values())
    sh = lambda r: r["gain"] / max(ctl[r["lang"]]["gain"], 1e-9)
    md = ["## T361: short words one letter, long words two\n",
          f"Words of 1-{SHORT} glyphs carry one letter, longer words a letter pair. Solver: T347 (Rust), {S.RESTARTS} restarts x {S.MOVES:,} moves, "
          f"letter model of order {S.ORDER} (capped for large alphabets), word types seen {S.MINCOUNT}+ times. Solvable: >= {SOLVABLE:.0%} of letters.\n",
          "| Language | Control: letters recovered | Model order |", "|---|---:|---:|"]
    md += [f"| {lg} | {ctl[lg]['acc']:.0%} | {ctl[lg]['order']} |" for lg in S.LANGS if lg in ctl]
    if vo:
        md += ["\n| Layout | Language | Gain | Control gain | Share | Decoded start |", "|---|---|---:|---:|---:|---|"]
        md += [f"| {r['layout']} | {r['lang']} | {r['gain']:+.4f} | {ctl[r['lang']]['gain']:+.4f} | {sh(r):.2f} | `{r['real']['text'][:60]}` |" for r in sorted(vo, key=lambda r: -sh(r))]
    if not ns: verdict = "control-failed: the solver cannot read this design even on known text"
    elif not vo: verdict = "pending: Voynich phase not run"
    else:
        b = max(vo, key=sh); rv = max((sh(r) for r in vo if r is not b and r["layout"] == b["layout"]), default=float("-inf"))
        verdict = ("candidate decode: inspect before any claim" if sh(b) >= .5 and sh(b) - rv >= .2 else
                   "refuted: no solvable language reaches half its control's gain with a 0.2 lead" if ns >= 4 else "undecided: fewer than 4 solvable controls")
    md += ["", f"- Solvable controls: {ns} of {len(ctl)}. Rule, fixed before the run: control-failed if none is solvable; candidate if a share >= 0.5 "
           f"leads the next language by 0.2; refuted if not and >= 4 controls are solvable; else undecided. Verdict: {verdict}\n"]
    (od / "t361.md").write_text("\n".join(md)); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    S.MOVES = int(sys.argv[8]) if len(sys.argv) > 8 else S.MOVES
    S.RESTARTS = int(sys.argv[9]) if len(sys.argv) > 9 else 8
    ARGS = (repo, bib, dl); od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    if phase == "control": run([("control", lg, "B") for lg in S.LANGS], workers, od / "control.jsonl")
    elif phase == "voynich": run([("voynich", r["lang"], L) for r in S.load(od / "control.jsonl") if r["acc"] >= SOLVABLE for L in "AB"], workers, od / "voynich.jsonl")
    report(od)
