"""T346: decode attempt. Each Voynich word is taken as one plaintext letter written with one of many homophones (T335's structure: the
pen picks the first glyph, the key column gives the letter). A simulated-annealing homophonic solver assigns a letter to every word type
seen at least twice, scored by a letter trigram model of each candidate language; the same text with its words shuffled within each page
is solved the same way, and the language's gain is the score difference.
Usage: t346_decode.py REPO BIBLES WORK DL MODE OUT.md [LANG...]
MODE control or control:LANG: a held-out text (German by default) enciphered by the T335 process with a random homophonic key (layout B spellings), solved under each
language. MODE A or B: the Voynich layout, solved under each language."""
import collections, json, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t331_edge_chained as C  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from scorecard import skeleton, structure  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t334_family_tables import Tables  # noqa: E402
from t335_left_to_right import generate  # noqa: E402
from t227_228 import bible_u  # noqa: E402

T = C.T
LANGS = ["Latin", "Italian", "German", "French", "Spanish", "Portuguese", "Czech", "Polish", "Hungarian", "Croatian", "Dutch",
         "Greek", "Hebrew", "Arabic", "Turkish", "English"]
MOVES, RESTARTS, MINCOUNT, HOLD, LAMBDA = 2_000_000, 3, 2, 30000, 1.0


def bible_letters(bib, lang, part):
    ws = [clean(w) for w in bible_u(bib, lang)]; ws = [w for w in ws if w]
    return "".join(ws[:HOLD] if part == "head" else ws[HOLD:])


class LM:
    """Interpolated letter trigram model in natural-log probabilities."""
    def __init__(self, text):
        self.al = sorted(set(text)); ix = {c: i for i, c in enumerate(self.al)}; A = self.A = len(self.al); s = [ix[c] for c in text]
        u = collections.Counter(s); b = collections.Counter(zip(s, s[1:])); t = collections.Counter(zip(s, s[1:], s[2:])); n = len(s)
        self.freq = [u[i] / n for i in range(A)]; self.lp = [0.0] * A ** 3
        for x in range(A):
            for y in range(A):
                cxy = b[(x, y)]; cy = u[y]
                for z in range(A):
                    p = .1 * (u[z] + 1) / (n + A) + .3 * (b[(y, z)] + .1) / (cy + .1 * A) + .6 * ((t[(x, y, z)] + .01) / (cxy + .01 * A) if cxy else (b[(y, z)] + .1) / (cy + .1 * A))
                    self.lp[(x * A + y) * A + z] = math.log(p)


def solve(seq, lm, rnd, moves=None):
    """seq: type ids (-1 for words seen once). Score = trigram log-probability + LAMBDA x the letter-frequency fit (minus N x KL of the
    decoded letter shares from the language's), so the search can't collapse onto the commonest letters.
    Returns (best trigram score per scored trigram, key)."""
    moves = moves or MOVES
    A, lp = lm.A, lm.lp; ntype = max(seq) + 1; occ = [[] for _ in range(ntype)]
    for i, t in enumerate(seq):
        if t >= 0: occ[t].append(i)
    cnt = [len(o) for o in occ]; n = len(seq); tot = sum(cnt); q = [max(f, 1e-6) for f in lm.freq]
    ok = [i >= 2 and seq[i] >= 0 and seq[i - 1] >= 0 and seq[i - 2] >= 0 for i in range(n)]; nscored = sum(ok)
    kl = lambda m, c: m * math.log(m / (tot * q[c])) if m > 0 else 0.0
    best = (-1e18, None)
    for _ in range(RESTARTS):
        K = [0] * ntype; mass = [0] * A
        for t in sorted(range(ntype), key=lambda t: -cnt[t]):
            c = max(range(A), key=lambda c: q[c] - mass[c] / tot + rnd.random() * 1e-3); K[t] = c; mass[c] += cnt[t]
        L = [K[t] if t >= 0 else 0 for t in seq]
        tri = lambda i: lp[(L[i - 2] * A + L[i - 1]) * A + L[i]] if ok[i] else 0.0
        ts = sum(tri(i) for i in range(n)); score = ts - LAMBDA * sum(kl(mass[c], c) for c in range(A)); kbest, sbest, tbest = K[:], score, ts
        aff = [sorted({j for i in occ[t] for j in (i, i + 1, i + 2) if j < n}) for t in range(ntype)]
        types = [t for t in range(ntype) if cnt[t]]; T0, T1 = 2.0, .01
        for m in range(moves):
            temp = T0 * (T1 / T0) ** (m / moves); t = rnd.choice(types); c = rnd.randrange(A); a = K[t]
            if c == a: continue
            js = aff[t]; old = sum(tri(j) for j in js)
            for i in occ[t]: L[i] = c
            dt = sum(tri(j) for j in js) - old; k = cnt[t]
            dk = kl(mass[a] - k, a) + kl(mass[c] + k, c) - kl(mass[a], a) - kl(mass[c], c); d = dt - LAMBDA * dk
            if d >= 0 or rnd.random() < math.exp(d / temp): K[t] = c; mass[a] -= k; mass[c] += k; score += d; ts += dt
            else:
                for i in occ[t]: L[i] = a
            if score > sbest: sbest, kbest, tbest = score, K[:], ts
        if sbest > best[0]: best = (sbest, kbest, tbest)
    return best[2] / max(nscored, 1), best[1]


def to_seq(words, mincount=None):
    mincount = mincount or MINCOUNT; c = collections.Counter(words); ids = {w: i for i, w in enumerate(sorted((w for w in c if c[w] >= mincount), key=lambda w: (-c[w], w)))}
    return [ids.get(w, -1) for w in words], ids


def pages_words(TT):
    return [[w for para in pg for ln in para for w in ln] for pg in TT]


def shuffled(pages, rnd):
    out = []
    for p in pages: q = p[:]; rnd.shuffle(q); out += q
    return out


def random_key(TB, toks, rnd):
    """Homophonic key with an unknown assignment: under each first glyph, every letter gets one rest (random order), then the remaining
    rests go to letters at random in proportion to letter frequency."""
    by_g = collections.defaultdict(dict)
    for r, c in TB.fam.items():
        for g, v in c.items(): by_g[g][r] = v
    fu = collections.Counter(toks); units = sorted(fu); w = [fu[u] for u in units]
    spell = collections.defaultdict(lambda: collections.defaultdict(list)); dec = {}
    for g in sorted(by_g):
        rests = sorted(by_g[g]); rnd.shuffle(rests); order = units[:]; rnd.shuffle(order)
        for u, r in zip(order, rests): spell[u][g].append(r); dec[(g, r)] = u
        for r in rests[len(order):]: u = rnd.choices(units, w)[0]; spell[u][g].append(r); dec[(g, r)] = u
    return by_g, spell, dec


def run(name, pages, truth, langs, lms, rnd):
    words = [w for p in pages for w in p]; seq, ids = to_seq(words); sh, _ = to_seq(shuffled(pages, rnd)); rows = []
    for lg in langs:
        lm = lms[lg]; s_real, K = solve(seq, lm, rnd); s_shuf, _ = solve(sh, lm, rnd)
        dec = "".join(lm.al[K[t]] if t >= 0 else "." for t in seq)
        acc = (sum(1 for t, x in zip(seq, truth) if t >= 0 and lm.al[K[t]] == x) / max(sum(t >= 0 for t in seq), 1)) if truth else None
        rows.append(dict(lang=lg, real=s_real, shuf=s_shuf, gain=s_real - s_shuf, acc=acc, sample=dec[:300]))
        print(f"{name} {lg}: real {s_real:.4f} shuffled {s_shuf:.4f} gain {s_real - s_shuf:+.4f}" + (f" acc {acc:.3f}" if acc is not None else ""), file=sys.stderr, flush=True)
    known = sum(t >= 0 for t in seq) / len(seq)
    return dict(name=name, tokens=len(seq), types=len(ids), known=known, rows=rows)


def report(res, self_scores):
    md = [f"### {res['name']}: {res['tokens']:,} words, {res['types']:,} types decoded (seen {MINCOUNT}+ times), covering {res['known']:.1%} of words\n",
          "| Language | Score per trigram, real order | Shuffled within page | Gain | Gain / language's own text gain | Letters right |", "|---|---:|---:|---:|---:|---:|"]
    for r in sorted(res["rows"], key=lambda r: -r["gain"]):
        acc = "" if r["acc"] is None else f"{r['acc']:.1%}"
        md.append(f"| {r['lang']} | {r['real']:.4f} | {r['shuf']:.4f} | {r['gain']:+.4f} | {r['gain'] / self_scores[r['lang']]:.2f} | {acc} |")
    top = max(res["rows"], key=lambda r: r["gain"]); md += ["", f"Decoded start under {top['lang']} (`.` = word seen once):", "", "```", top["sample"], "```", ""]
    return md


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, mode, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5], Path(sys.argv[6])
    langs = sys.argv[7:] or LANGS; rnd = random.Random(346)
    plang = mode.split(":")[1] if mode.startswith("control:") else "German"
    lms = {lg: LM(bible_letters(bib, lg, "tail")) for lg in set(langs) | {plang}}
    own = {}
    for lg in langs:  # gain of the language's own plain text (real order vs letters shuffled within 2,000-letter blocks), the scale for gains
        txt = bible_letters(bib, lg, "head")[:60000]; lm = lms[lg]; ix = {c: i for i, c in enumerate(lm.al)}; s = [ix[c] for c in txt if c in ix]
        sc = lambda s: sum(lm.lp[(s[i - 2] * lm.A + s[i - 1]) * lm.A + s[i]] for i in range(2, len(s))) / (len(s) - 2)
        sh = []; [sh.extend(rnd.sample(s[i:i + 2000], len(s[i:i + 2000]))) for i in range(0, len(s), 2000)]; own[lg] = sc(s) - sc(sh)
    md = [f"## T346 decode attempt: {mode}\n", f"Solver: {RESTARTS} restarts x {MOVES:,} annealing moves; types seen fewer than {MINCOUNT} times left unknown; letter-frequency weight {LAMBDA}. "
          f"Language models: letter trigrams from each Bible after word {HOLD:,}; plaintext for the control from the first {HOLD:,} words.\n"]
    if mode.startswith("control"):
        V = structure("B"); sk = skeleton(V); ratio = edge_ratio(V); M = C.margin_ratio(V); TB = Tables(V)
        allf = collections.Counter(w[0] for pg in V for para in pg for ln in para for w in ln); Pg = {g: v / sum(allf.values()) for g, v in allf.items()}
        plain = bible_letters(bib, plang, "head"); n = sum(nw for pg in sk for nw, _ in pg); toks = list(plain[:n])
        by_g, spell, dec = random_key(TB, toks, random.Random(1))
        TT, used = generate(TB, by_g, spell, Pg, toks, sk, ratio, M, 1, 1, 3, 7, lam=1.3, phi=.05)
        pages = [[tuple(w) for w in p] for p in pages_words(TT)]; truth = "".join(used)
        res = run(f"Control: {plang} enciphered with a random homophonic key (layout B spellings)", pages, truth, langs, lms, rnd)
    else:
        P = T.build(T.zl_lines(repo), mode, T.headers(repo)); by = collections.defaultdict(list)
        for p in P: by[p["page"]] += [tuple(w) for l in p["lines"] for w in l]
        res = run(f"Voynich {mode}", list(by.values()), None, langs, lms, rnd)
    md += report(res, own)
    md.append("Gain / own: the language's gain divided by the gain of its own plain text under its model (1 = as structured as real text).\n")
    outp.write_text("\n".join(md)); (outp.with_suffix(".json")).write_text(json.dumps(res, ensure_ascii=False)); print("\n".join(md))
