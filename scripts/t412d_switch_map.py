"""T412d: which choices inside a Voynich word are spelled, which are set by the neighbors, and which are free strokes?
Scribe's process tested: writing a word, the scribe makes a few small choices (how many e strokes, k or t, ch or sh, a q or not,
a or o before the closer, l or r at the end, a d before y). Each choice is either (spelled) fixed by the word he is writing, as
letters are in a known spelling; (context-set) left free by the word but set by the words around it, as an inflected ending is
set by agreement and government, or as the junction sets an end glyph; or (free stroke) set by neither, as T412b found for the
e-run (a pen habit, a count, or a page-level drift).
For each switch: tokens (page, frame, value, ...) where the frame is the word with the switch masked; only tokens whose frame
occurs >= 10 times (T412b2: rare frames cap the frame share). Frame share R = excess I(value; frame) / H(value), null = values
shuffled within page (t412b.share). Context: excess I(value; previous word's last glyph | frame) and I(value; next word's first
glyph | frame), null = values shuffled within frame (t412b.anatomy), z.
Switches: e-run and i-run length (T412b units); k/t (words with one gallows, a plain k or t); ch/sh (words with one bench);
q (o-initial words with or without a q before the o); a/o (the single a or o directly before i, l, r, m, n or s); l/r as the last
glyph; d before a final y (chedy vs chey).
Natural controls (Latin, Italian, German Bible words poured into the Voynich's ZL lines): the three final-letter pairs and the two
non-final letter pairs sharing the most common frames (frames >= 10 tokens holding both letters >= 2 times each). Free plant:
Latin's top final pair with values shuffled within page.
Rule, fixed before running. Per switch and cell: "spelled" if R >= .5; else "context-set" if either context z >= 4; else "free
stroke" if both context z < 3; else "unclear". Controls pass if (1) in every language at least one final-letter pair reads
context-set or spelled with a context z >= 4 (the context measure finds agreement), and (2) the free plant reads free stroke.
Verdict per switch and layout: the same reading in ZL and IT2a, else undecided. Control-failed: the Voynich is not scored.
Usage: t412d_switch_map.py REPO BIBLES WORK DL OUT.md"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t412b_run_lengths as b  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t392_cv_language import norm  # noqa: E402

MINF, SEED = 10, 4124
ALLG = {"t", "k", "p", "f", "cth", "ckh", "cph", "cfh"}


def tok(L, fn):
    """Apply fn(word) -> (frame, value) or None to every word; returns T412b-style tokens."""
    out = []
    for lg, pg, ws, gaps, st, en in L:
        for k, w in enumerate(ws):
            r = fn(tuple(w))
            if r: out.append((pg, r[0], r[1], k == len(ws) - 1, ws[k + 1][0] if k + 1 < len(ws) else "|", ws[k - 1][-1] if k else "|"))
    return out


def one(w, units, mask="#"):
    idx = [i for i, u in enumerate(w) if u in units]
    return idx[0] if len(idx) == 1 else None


def kt(w):
    g = [i for i, u in enumerate(w) if u in ALLG]
    return (w[:g[0]] + ("G",) + w[g[0] + 1:], w[g[0]]) if len(g) == 1 and w[g[0]] in ("k", "t") else None


def chsh(w):
    i = one(w, {"ch", "sh"}); return (w[:i] + ("B",) + w[i + 1:], w[i]) if i is not None else None


def q(w):
    if w[:2] == ("q", "o"): return (w[1:], "q")
    if w[:1] == ("o",): return (w, "-")
    return None


def ao(w):
    idx = [i for i, u in enumerate(w) if u in ("a", "o") and i + 1 < len(w) and w[i + 1] in ("i", "l", "r", "m", "n", "s")]
    return (w[:idx[0]] + ("V",) + w[idx[0] + 1:], w[idx[0]]) if len(idx) == 1 else None


def lr(w):
    return (w[:-1], w[-1]) if len(w) >= 2 and w[-1] in ("l", "r") else None


def dy(w):
    if len(w) >= 3 and w[-2:] == ("d", "y"): return (w[:-2] + ("y",), "d")
    if len(w) >= 2 and w[-1] == "y": return (w, "-")
    return None


def common(T):
    c = collections.Counter(t[1] for t in T); return [t for t in T if c[t[1]] >= MINF]


def run(L, g):
    return [t for t in b.runs(L, g)]


VOY = {"e-run": lambda L: run(L, "e"), "i-run": lambda L: run(L, "i"), "k/t": lambda L: tok(L, kt), "ch/sh": lambda L: tok(L, chsh),
       "q before o": lambda L: tok(L, q), "a/o before closer": lambda L: tok(L, ao), "l/r last": lambda L: tok(L, lr), "d before final y": lambda L: tok(L, dy)}


def pair_fn(x, y, final):
    def f(w):
        if final:
            return (w[:-1], w[-1]) if len(w) >= 2 and w[-1] in (x, y) else None
        idx = [i for i, u in enumerate(w[:-1]) if u in (x, y)]
        return (w[:idx[0]] + ("#",) + w[idx[0] + 1:], w[idx[0]]) if len(idx) == 1 else None
    return f


def top_pairs(L, final, k):
    """Letter pairs sharing the most common frames (frames >= MINF tokens with both letters >= 2 times)."""
    fr = collections.defaultdict(collections.Counter)
    for l in L:
        for w in l[2]:
            w = tuple(w)
            if final and len(w) >= 2: fr[w[:-1]][w[-1]] += 1
            elif not final:
                for i in range(len(w) - 1): fr[w[:i] + ("#",) + w[i + 1:]][w[i]] += 1
    score = collections.Counter()
    for c in fr.values():
        if sum(c.values()) < MINF: continue
        ls = sorted(x for x, v in c.items() if v >= 2)
        for i in range(len(ls)):
            for j in range(i + 1, len(ls)): score[(ls[i], ls[j])] += 1
    return [p for p, _ in score.most_common(k)]


def read(R, a):
    zc = max(a["prev last"][1], a["next first"][1])
    return ("spelled" if R >= .5 else "context-set" if zc >= 4 else "free stroke" if a["prev last"][1] < 3 and a["next first"][1] < 3 else "unclear"), zc


def row(name, T, rnd):
    C = common(T); R, lo, hi = b.share(C, rnd); a = b.anatomy(C, rnd); rd, zc = read(R, a)
    vals = collections.Counter(t[2] for t in C); top = ", ".join(f"{k} {v / len(C):.2f}" for k, v in vals.most_common(3))
    return rd, zc, f"| {name} | {len(C)} | {top} | {R:.3f} ({lo:.3f} to {hi:.3f}) | {a['prev last'][0]:+.4f} ({a['prev last'][1]:.1f}) | " \
                   f"{a['next first'][0]:+.4f} ({a['next first'][1]:.1f}) | {a['page'][0]:+.4f} ({a['page'][1]:.1f}) | {rd} |"


HEAD = ["| Switch | Tokens (common frames) | Values | R frame share (95%) | Prev last glyph: bits (z) | Next first glyph: bits (z) | Page: bits (z) | Reading |",
        "|---|---:|---|---|---|---|---|---|"]

if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); rnd = random.Random(SEED)
    LZ = lines(repo / b.FILES["ZL"]); md = ["## T412d: spelled, context-set or free? A map of the switches inside the word\n",
                                             f"Common frames only (>= {MINF} tokens). R as T412b; context = excess I(value; neighbor | frame), null shuffles values within frame.\n",
                                             "### Natural controls (Bible words in the Voynich's ZL lines)\n"] + HEAD
    ok_ctx = True; LAT = None
    for lang in ("Latin", "Italian", "German"):
        P = pour(LZ, [w for w in (norm(x) for x in bible_u(bib, lang)) if w]); got = False
        for final, k in ((True, 3), (False, 2)):
            for x, y in top_pairs(P, final, k):
                rd, zc, s = row(f"{lang} {'final' if final else 'inside'} {x}/{y}", tok(P, pair_fn(x, y, final)), rnd); md.append(s)
                if final and zc >= 4: got = True
                if final and LAT is None and lang == "Latin": LAT = (P, x, y)
        ok_ctx &= got; print(lang, file=sys.stderr, flush=True)
    P, x, y = LAT; T = tok(P, pair_fn(x, y, True)); by = collections.defaultdict(list)
    for i, t in enumerate(T): by[t[0]].append(i)
    vals = [t[2] for t in T]
    for idx in by.values():
        v = [vals[i] for i in idx]; rnd.shuffle(v)
        for i, z in zip(idx, v): vals[i] = z
    rd_free, _, s = row(f"Latin final {x}/{y}, values shuffled within page (free plant)", [t[:2] + (v,) + t[3:] for t, v in zip(T, vals)], rnd); md.append(s)
    ok = ok_ctx and rd_free == "free stroke"
    md.append(f"\nControls: agreement found in every language {'pass' if ok_ctx else 'FAIL'}; free plant reads {rd_free} ({'pass' if rd_free == 'free stroke' else 'FAIL'}).\n")
    md += ["### Voynich" + ("" if ok else " (NOT SCORED: control failed; exploratory only)"), ""]
    res = {}
    for kk, f in b.FILES.items():
        L = LZ if kk == "ZL" else lines(repo / f)
        for lg in "AB":
            md += [f"#### {kk} {lg}", ""] + HEAD; S = [l for l in L if l[0] == lg]
            for name, fn in VOY.items():
                rd, zc, s = row(name, fn(S), rnd); md.append(s); res[(kk, lg, name)] = rd
            md.append(""); print(kk, lg, file=sys.stderr, flush=True)
    md += ["### Readings by switch", "", "| Switch | A (ZL / IT2a) | B (ZL / IT2a) | Verdict A | Verdict B |", "|---|---|---|---|---|"]
    for name in VOY:
        v = {lg: (res[("ZL", lg, name)] if res[("ZL", lg, name)] == res[("IT", lg, name)] else "undecided") for lg in "AB"}
        md.append(f"| {name} | {res[('ZL', 'A', name)]} / {res[('IT', 'A', name)]} | {res[('ZL', 'B', name)]} / {res[('IT', 'B', name)]} | {v['A']} | {v['B']} |")
    md.append(f"\nVerdict: {'control-failed' if not ok else 'see the readings by switch'}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
