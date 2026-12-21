"""T347: brute-force sweep of cipher-table designs x languages, each gated by its own positive control.
Designs (each Voynich word stands for one plaintext letter):
  word      the whole word is the token (homophones; the previous word's end only picks which homophone: T335)
  rest      the word without its first glyph is the token (the pen picks the first glyph, which carries nothing)
  core      the word without both end glyphs is the token
  ak_word   the previous word's last glyph picks one of several shifted tables: letter = base[word] + shift[previous end] (mod letters)
  ak_rest   as ak_word, with the word without its first glyph as the token
Phase control: each language's held-out Bible text is enciphered with each design and a random key (layout B spellings and junction),
then solved; a (design, language) pair is solvable if >= 60% of decoded letters are right.
Phase voynich: each solvable pair is solved on Voynich A and B, real order and words shuffled within page.
Usage: t347_design_sweep.py REPO BIBLES WORK DL OUTDIR WORKERS [control|voynich|report] [MOVES [RESTARTS [DESIGNS]]]"""
import array, collections, json, math, os, random, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t331_edge_chained as C  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from scorecard import skeleton, structure  # noqa: E402
from t346_decode import LM, bible_letters  # noqa: E402

T = C.T
LANGS = ["Latin", "Italian", "German", "French", "Spanish", "Portuguese", "Czech", "Polish", "Hungarian", "Croatian", "Dutch",
         "Greek", "Hebrew", "Arabic", "Turkish", "English"]
DESIGNS = ["word", "rest", "core", "ak_word", "ak_rest", "word2", "rest2", "core2"]  # a trailing 2: each token is a letter pair
MOVES, RESTARTS, MINCOUNT, LAMBDA, SOLVABLE, SEED = 4_000_000, 2, 5, 1.0, .60, 347
ORDER = int(os.environ.get("VOYNICH_ORDER", "3"))  # letters of context in the language model; above 3 needs the Rust solver
T0, T1 = float(os.environ.get("VOYNICH_T0", "2.0")), float(os.environ.get("VOYNICH_T1", "0.01"))  # Rust solver only: annealing start and end temperatures
GRATE = float(os.environ.get("VOYNICH_GRATE", ".5"))  # Rust solver only: share of moves that replace a whole letter pair
SRATE = float(os.environ.get("VOYNICH_SRATE", ".0005"))  # Rust solver only: share of moves that change a shift
NOISE_SET = [x for x in os.environ.get("VOYNICH_NOISE_SET", "").split(",") if x]  # Rust solver only: one run per start-key noise, same seed; the best score wins
NOISE_PARALLEL = os.environ.get("VOYNICH_NOISE_PARALLEL") == "1"  # run the NOISE_SET solves at once: one process each
ARGS = None
RUST = os.environ.get("VOYNICH_ANNEAL")  # path to solver/target/release/anneal; same algorithm, about 50x faster


def width(design): return 2 if design.endswith("2") else 1


def token(w, design):
    design = design.rstrip("2")
    if design in ("word", "ak_word"): return w
    if design in ("rest", "ak_rest"): return w[1:] or ("-",)
    return w[1:-1] or ("-",)


def solve(toks, prev, lm, rnd, autokey, groups=None, fixed=None, sides=None):
    """toks: type ids (-1 unknown); prev: index of the previous word's last glyph in the line, or -1 at a line start.
    Letter at i = (K[toks[i]] + S[prev[i]]) mod A, with S fixed at 0 unless autokey. Score = trigram log-probability minus
    LAMBDA x N x KL(decoded letter shares || language shares). Returns (trigram score per scored trigram, K, S)."""
    if RUST: return solve_rust(toks, prev, lm, rnd, autokey, groups, fixed, sides)
    assert sides is None, "sides need the Rust solver"
    A, lp = lm.A, lm.lp; nt = max(toks) + 1; ng = max(prev) + 2; n = len(toks); q = [max(f, 1e-6) for f in lm.freq]
    occ = [[] for _ in range(nt)]; gocc = [[] for _ in range(ng)]
    for i, t in enumerate(toks):
        if t >= 0: occ[t].append(i); gocc[prev[i] + 1].append(i)
    cnt = [len(o) for o in occ]; tot = sum(cnt)
    ok = [i >= 2 and toks[i] >= 0 and toks[i - 1] >= 0 and toks[i - 2] >= 0 for i in range(n)]; nsc = max(sum(ok), 1)
    kl = lambda m, c: m * math.log(m / (tot * q[c])) if m > 0 else 0.0
    aff = lambda idx: sorted({j for i in idx for j in (i, i + 1, i + 2) if j < n})
    taff = [aff(o) for o in occ]; gaff = [aff(o) for o in gocc] if autokey else None
    best = (-1e18, None, None, 0.0)
    for _ in range(RESTARTS):
        K = [0] * nt; S = [0] * ng; mass = [0] * A
        for t in sorted(range(nt), key=lambda t: -cnt[t]):
            c = max(range(A), key=lambda c: q[c] - mass[c] / tot + rnd.random() * 1e-3); K[t] = c; mass[c] += cnt[t]
        if autokey:
            S = [0] + [rnd.randrange(A) for _ in range(ng - 1)]; mass = [0] * A
        L = [(K[t] + S[prev[i] + 1]) % A if t >= 0 else 0 for i, t in enumerate(toks)]
        if autokey:
            for i, t in enumerate(toks):
                if t >= 0: mass[L[i]] += 1
        tri = lambda i: lp[(L[i - 2] * A + L[i - 1]) * A + L[i]] if ok[i] else 0.0
        ts = sum(tri(i) for i in range(n)); score = ts - LAMBDA * sum(kl(mass[c], c) for c in range(A)); sb, kb, sbb, tb = score, K[:], S[:], ts
        types = [t for t in range(nt) if cnt[t]]; gl = [g for g in range(1, ng) if gocc[g]] if autokey else []; T0, T1 = 2.0, .01
        for m in range(MOVES):
            temp = T0 * (T1 / T0) ** (m / MOVES)
            if gl and rnd.random() < .0005: idx, which = gocc[rnd.choice(gl)], "S"
            else: which = "K"
            if which == "K":
                t = rnd.choice(types); c = rnd.randrange(A)
                if c == K[t]: continue
                idx, js, dkey = occ[t], taff[t], c - K[t]
            else:
                g = prev[idx[0]] + 1; c = rnd.randrange(A)
                if c == S[g]: continue
                js, dkey = gaff[g], c - S[g]
            old = sum(tri(j) for j in js); moved = collections.Counter()
            for i in idx: a = L[i]; b = (a + dkey) % A; moved[(a, b)] += 1; L[i] = b
            dt = sum(tri(j) for j in js) - old; delta = collections.Counter()
            for (a, b), k in moved.items(): delta[a] -= k; delta[b] += k
            dk = sum(kl(mass[x] + d, x) - kl(mass[x], x) for x, d in delta.items() if d); d = dt - LAMBDA * dk
            if d >= 0 or rnd.random() < math.exp(d / temp):
                for x, dd in delta.items(): mass[x] += dd
                if which == "K": K[t] = c
                else: S[g] = c
                score += d; ts += dt
            else:
                for i in idx: L[i] = (L[i] - dkey) % A
            if score > sb: sb, kb, sbb, tb = score, K[:], S[:], ts
        if sb > best[0]: best = (sb, kb, sbb, tb)
    return best[3] / nsc, best[1], best[2]


class NLM:
    """Letter n-gram model, each order backing off to the one below: p_k(z|h) = (c(hz) + B p_(k-1)(z|h')) / (c(h) + B).
    lp holds natural logs for every A^order context and letter, the oldest letter most significant."""
    def __init__(self, text, order, beta=2.0):
        self.al = sorted(set(text)); ix = {c: i for i, c in enumerate(self.al)}; A = self.A = len(self.al); s = [ix[c] for c in text]; n = len(s)
        u = collections.Counter(s); self.freq = [u[i] / n for i in range(A)]; p = [(u[z] + 1) / (n + A) for z in range(A)]; self.order = order
        for k in range(2, order + 1):
            grams = collections.Counter(zip(*(s[j:] for j in range(k)))); ctx = collections.Counter(); q = p * A; low = A ** (k - 2)
            for g, c in grams.items(): ctx[g[:-1]] += c
            for h, ch in ctx.items():
                hi = 0
                for x in h: hi = hi * A + x
                base = (hi % low) * A
                for z in range(A): q[hi * A + z] = (grams.get(h + (z,), 0) + beta * p[base + z]) / (ch + beta)
            p = q
        self.lp = [math.log(x) for x in p]


def lpfile(lm):
    if not hasattr(lm, "lpf"):
        fd, lm.lpf = tempfile.mkstemp(suffix=".lp")
        with os.fdopen(fd, "wb") as f: array.array("d", lm.lp).tofile(f)
    return lm.lpf


def solve_rust(toks, prev, lm, rnd, autokey, groups=None, fixed=None, sides=None):
    fixed = fixed or {}
    groups = groups or [[v] for v in range(max(toks) + 1)]
    head = f"solve {lm.A} {LAMBDA!r} {MOVES} {RESTARTS} {rnd.getrandbits(63)} {int(autokey)} {T0!r} {T1!r} {SRATE!r} {getattr(lm, 'order', 3)} {lpfile(lm)} {len(toks)}"
    gs = " ".join(f"{len(g)} " + " ".join(map(str, g)) for g in groups)
    body = " ".join([head, " ".join(map(repr, lm.freq)), " ".join(map(str, toks)), " ".join(map(str, prev)), str(len(groups)), gs, " ".join(map(repr, lm.pf)), repr(GRATE), str(len(fixed))] + [f"{v} {c}" for v, c in sorted(fixed.items())] + ([str(len(sides))] + list(map(str, sides)) if sides else []))
    def one(noise):
        env = None if noise is None else {**os.environ, "VOYNICH_INIT_NOISE": noise}
        return subprocess.run([RUST], input=body, capture_output=True, text=True, check=True, env=env).stdout.split("\n")
    noises = NOISE_SET or [None]
    if NOISE_PARALLEL and len(noises) > 1:
        with ThreadPoolExecutor(len(noises)) as ex: outs = list(ex.map(one, noises))
    else: outs = map(one, noises)
    best = None
    for out in outs:
        if best is None or float(out[0]) > best[0]: best = (float(out[0]), [int(x) for x in out[1].split()], [int(x) for x in out[2].split()])
    return best


def encode_stream(pages, design):
    """pages: lists of lines of glyph-tuple words. Returns token strings, previous-end glyphs (None at a line start), and per-page lengths."""
    tk, pv, sizes = [], [], []
    for pg in pages:
        n0 = len(tk)
        for ln in pg:
            for k, w in enumerate(ln): tk.append(token(w, design)); pv.append(ln[k - 1][-1] if k else None)
        sizes.append(len(tk) - n0)
    return tk, pv, sizes


def ids(tk, pv):
    c = collections.Counter(tk); tid = {w: i for i, w in enumerate(sorted((w for w in c if c[w] >= MINCOUNT), key=lambda w: (-c[w], w)))}
    gs = sorted({g for g in pv if g is not None}); gid = {g: i for i, g in enumerate(gs)}
    return [tid.get(w, -1) for w in tk], [gid[g] if g is not None else -1 for g in pv], len(tid)


def shuffle_pages(pages, rnd):
    """Words shuffled within each page, line lengths kept."""
    out = []
    for pg in pages:
        ws = [w for ln in pg for w in ln]; rnd.shuffle(ws); it = iter(ws); out.append([[next(it) for _ in ln] for ln in pg])
    return out


def cipher(design, lm, plain, V, rnd):
    """Encipher plaintext letters with a random key of the given design, laid out like Voynich B. The junction picks the first glyph
    (ratio^1 to the previous end) among glyphs under which the target symbol has a spelling; the rest is drawn by its Voynich count."""
    words = [w for pg in V for para in pg for ln in para for w in ln]; ratio = edge_ratio(V); sk = skeleton(V); A = lm.A; ix = {c: i for i, c in enumerate(lm.al)}
    tc = collections.Counter(token(w, design) for w in words); toks = sorted(tc); rnd.shuffle(toks)
    first = collections.defaultdict(collections.Counter)
    for w in words: first[token(w, design)][w] += 1
    if width(design) == 1: un, uf, pseq = list(lm.al), [lm.freq[c] for c in range(A)], [ix[c] for c in plain]
    else:
        pairs = [tuple(plain[k:k + 2]) for k in range(0, len(plain) - 1, 2)]; pc = collections.Counter(pairs)
        un = sorted(pc, key=lambda u: (-pc[u], u)); uix = {u: k for k, u in enumerate(un)}; uf = [pc[u] for u in un]; pseq = [uix[u] for u in pairs]
    U = len(un); key = {}
    for c, t in zip(range(U), toks): key[t] = c
    for t in toks[U:]: key[t] = rnd.choices(range(U), uf)[0]
    by = collections.defaultdict(list)
    for t, c in key.items(): by[c].append(t)
    shift = collections.defaultdict(int)
    if design.startswith("ak_"):
        for g in sorted({w[-1] for w in words}): shift[g] = rnd.randrange(A)
    grp = {}
    for c in range(U):
        g = collections.defaultdict(list)
        for t in by[c]:
            for w, k in first[t].items(): g[w[0]].append((w, k))
        grp[c] = {h: (sum(k for _, k in v), [w for w, _ in v], [k for _, k in v]) for h, v in g.items()}
    for c in range(U):
        if not grp[c]: grp[c] = grp[c % len(toks)]  # more letter pairs than token types: share another pair's spellings

    def pick(c, prev):
        hs = list(grp[c]); h = rnd.choices(hs, [grp[c][x][0] * (ratio(prev, x) if prev is not None else 1) for x in hs])[0]
        return rnd.choices(grp[c][h][1], grp[c][h][2])[0]

    pages, i, truth = [], 0, []
    for pg in sk:
        lines_pg = []
        for nw, wd in pg:
            line, cl = [], 0
            for _ in range(nw):
                if i >= len(pseq): break
                prev = line[-1][-1] if line else None; u = pseq[i]
                w = pick((u - shift[prev]) % A if prev is not None and shift else u, prev)
                if line and cl + len(w) > wd:
                    lines_pg.append(line); line, cl = [], 0; w = pick(u, None)
                line.append(w); cl += len(w); truth += list(un[u]) if width(design) == 2 else [un[u]]; i += 1
            if line: lines_pg.append(line)
        if lines_pg: pages.append(lines_pg)
    return pages, truth


def job(spec):
    kind, design, lang, layout = spec; repo, bib, dl = ARGS; mx.setup(str(repo), str(dl)); rnd = random.Random(f"{SEED}-{kind}-{design}-{lang}-{layout}")
    text = bible_letters(bib, lang, "tail"); o = ORDER
    while o > 3 and len(set(text)) ** o > 3e7: o -= 1  # cap the table near 240 MB for large alphabets
    lm = NLM(text, o) if o > 3 else LM(text); ak = design.startswith("ak_"); ix = {c: i for i, c in enumerate(lm.al)}
    pc = collections.Counter(zip(text, text[1:])); lm.pf = [pc[(x, y)] for x in lm.al for y in lm.al]
    if kind == "control":
        V = structure("B"); n = sum(1 for pg in V for para in pg for ln in para for w in ln)
        pages, truth = cipher(design, lm, bible_letters(bib, lang, "head")[:n * width(design)], V, rnd)
    else:
        P = T.build(T.zl_lines(repo), layout, T.headers(repo)); by = collections.defaultdict(list)
        for p in P: by[p["page"]] += [[tuple(w) for w in l] for l in p["lines"]]
        pages, truth = list(by.values()), None
    out = {}
    for order, pg in (("real", pages), ("shuffled", shuffle_pages(pages, rnd))):
        tk, pv, _ = encode_stream(pg, design); seq, prev, ntype = ids(tk, pv)
        groups = None
        if width(design) == 2: seq, prev, groups = [t * 2 + j if t >= 0 else -1 for t in seq for j in (0, 1)], [-1] * (2 * len(seq)), [[2 * t, 2 * t + 1] for t in range(ntype)]
        s, K, S = solve(seq, prev, lm, rnd, ak, groups)
        L = [(K[t] + (S[p + 1] if ak else 0)) % lm.A if t >= 0 else -1 for t, p in zip(seq, prev)]
        out[order] = dict(score=s, types=ntype, known=sum(t >= 0 for t in seq) / len(seq), text="".join(lm.al[x] if x >= 0 else "." for x in L[:400]))
        if order == "real" and truth: out["acc"] = sum(1 for x, y in zip(L, truth) if x >= 0 and lm.al[x] == y) / max(sum(x >= 0 for x in L), 1)
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)
    return dict(kind=kind, design=design, lang=lang, layout=layout, gain=out["real"]["score"] - out["shuffled"]["score"], **out)


def init(args, moves, restarts):
    global ARGS, MOVES, RESTARTS
    ARGS, MOVES, RESTARTS = args, moves, restarts


def run(specs, workers, path):
    done = set()
    if path.exists():
        for line in path.read_text().splitlines(): r = json.loads(line); done.add((r["kind"], r["design"], r["lang"], r["layout"]))
    todo = [s for s in specs if tuple(s) not in done]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(ARGS, MOVES, RESTARTS)) as ex, open(path, "a") as f:
        for r in ex.map(job, todo):
            f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            print(f"{r['kind']} {r['design']} {r['lang']} {r['layout']}: gain {r['gain']:+.4f}" + (f" acc {r['acc']:.3f}" if "acc" in r else ""), file=sys.stderr, flush=True)


def load(path): return [json.loads(l) for l in path.read_text().splitlines()] if path.exists() else []


def report(od):
    ctl = {(r["design"], r["lang"]): r for r in load(od / "control.jsonl")}; vo = load(od / "voynich.jsonl"); cols = [d for d in DESIGNS if any(k[0] == d for k in ctl)]
    md = ["## T347: cipher-table designs x languages, each gated by its own control\n",
          f"Each Voynich token is one plaintext letter (designs ending in 2: one letter pair). Solver: {RESTARTS} restarts x {MOVES:,} annealing moves, word tokens seen {MINCOUNT}+ times, "
          f"letter-frequency weight {LAMBDA}. A pair is solvable if its control decodes >= {SOLVABLE:.0%} of letters.\n",
          "### Controls: letters recovered\n", "| Language | " + " | ".join(cols) + " |", "|---|" + "---:|" * len(cols)]
    for lg in LANGS:
        md.append(f"| {lg} | " + " | ".join(f"{ctl[(d, lg)]['acc']:.0%}" if (d, lg) in ctl else "" for d in cols) + " |")
    md += ["\n### Voynich: gain (real order minus shuffled) as a share of the control's gain, solvable pairs only\n",
           "| Layout | Design | Language | Gain | Control gain | Share | Decoded start |", "|---|---|---|---:|---:|---:|---|"]
    for r in sorted(vo, key=lambda r: -(r["gain"] / max(ctl[(r["design"], r["lang"])]["gain"], 1e-9))):
        c = ctl[(r["design"], r["lang"])]; md.append(f"| {r['layout']} | {r['design']} | {r['lang']} | {r['gain']:+.4f} | {c['gain']:+.4f} | "
                                                     f"{r['gain'] / max(c['gain'], 1e-9):.2f} | `{r['real']['text'][:60]}` |")
    best = max(vo, key=lambda r: r["gain"] / max(ctl[(r["design"], r["lang"])]["gain"], 1e-9)) if vo else None
    if best:
        sh = lambda r: r["gain"] / max(ctl[(r["design"], r["lang"])]["gain"], 1e-9); share = sh(best)
        rival = max((sh(r) for r in vo if r is not best and r["layout"] == best["layout"] and r["design"] == best["design"]), default=float("-inf"))
        ok = share >= .5 and share - rival >= .2
        md.append(f"\n- Best: {best['layout']} {best['design']} {best['lang']}, share {share:.2f}; next language in that layout and design {rival:.2f}. "
                  + ("Candidate decode (share >= 0.5, lead >= 0.2): inspect the text before any claim." if ok else "No decode: no solvable pair reaches half its control's gain with a 0.2 lead."))
    (od / "t347.md").write_text("\n".join(md) + "\n"); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    MOVES = int(sys.argv[8]) if len(sys.argv) > 8 else MOVES
    RESTARTS = int(sys.argv[9]) if len(sys.argv) > 9 else RESTARTS
    ARGS = (repo, bib, dl); od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    designs = sys.argv[10].split(",") if len(sys.argv) > 10 else DESIGNS[:5]
    if phase == "control": run([("control", d, lg, "B") for d in designs for lg in LANGS], workers, od / "control.jsonl")
    elif phase == "voynich":
        ok = [(r["design"], r["lang"]) for r in load(od / "control.jsonl") if r["acc"] >= SOLVABLE]
        run([("voynich", d, lg, Lg) for d, lg in ok for Lg in "AB"], workers, od / "voynich.jsonl")
    report(od)
