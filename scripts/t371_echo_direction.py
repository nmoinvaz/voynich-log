"""T371: which way does the vertical echo run? A scribe who glances up while writing can copy only from the line above, since the line
below is not written yet: the lower word of an echo pair takes an atypical first glyph. A copyist working line for line from an
exemplar also anticipates the exemplar's next line, so upper words take atypical first glyphs too.
Atypicality: log P(first glyph | rest of word) over the whole text, centred per first glyph; words whose rest occurs < MINREST times are
skipped. Pairs: T358's d = 0 pairs (non-first lower word, the word straight above, no-gap lines of one paragraph) sharing a first glyph.
Null: T357's within-stratum permutation (page, fifth of the line, line parity; no self-matches).
Controls: Latin Bible poured into the Voynich's lines and the T331 generator B (seed 7), each plain, with first glyphs copied from the
word above (perseveration), and half from above, half from below (anticipation), at the rate that gives the Voynich's excess.
Usage: t371_echo_direction.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md [NPERM]"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t348_vertical_avoid import cover, offsets  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t357_null_audit import collect, ok, same_para  # noqa: E402
from t358_vertical_echo import from_t331  # noqa: E402

NPERM, MINREST, ALPHA = 1000, 5, .5


def typicality(L):
    c = collections.Counter((w[1:], w[0]) for l in L for w in l[2]); rest = collections.Counter()
    for (r, _), n in c.items(): rest[r] += n
    G = len({g for _, g in c}); t = {}
    for (r, g), n in c.items():
        if rest[r] >= MINREST: t[(g,) + r] = math.log((n + ALPHA) / (rest[r] + ALPHA * G))
    by = collections.defaultdict(list)
    for l in L:
        for w in l[2]:
            if w in t: by[w[0]].append(t[w])
    mean = {g: statistics.mean(v) for g, v in by.items()}
    return {w: v - mean[w[0]] for w, v in t.items()}


def lev(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]


def measure(L, r, nperm):
    L = [(a, b, [tuple(w) for w in ws], g, s, e) for a, b, ws, g, s, e in L]
    P = collect(L, r)["d0"]; t = typicality(L); U = [p[1] for p in P]; W = [p[2] for p in P]; st = collections.defaultdict(list)
    for i, p in enumerate(P): st[p[0]].append(i)
    cls = lambda u, w: "exact" if u == w else "one edit" if lev(u, w) == 1 else "first glyph only" if u[0] == w[0] else None

    def stats(ws):
        m, lo, up, k = 0, 0., 0., 0; cc = collections.Counter()
        for u, w in zip(U, ws):
            c = cls(u, w)
            if c: cc[c] += 1
            if u[0] != w[0]: continue
            m += 1
            if u in t and w in t: lo += t[w]; up += t[u]; k += 1
        return m, lo / max(k, 1), up / max(k, 1), cc

    om, olo, oup, occ = stats(W); nm, nlo, nup, ncc = [], [], [], collections.defaultdict(list)
    for _ in range(nperm):
        nb = W[:]
        for idx in st.values():
            v = [W[i] for i in idx]; r.shuffle(v)
            for i, x in zip(idx, v): nb[i] = x
        m, lo, up, cc = stats(nb); nm.append(m); nlo.append(lo); nup.append(up)
        for c in ("exact", "one edit", "first glyph only"): ncc[c].append(cc[c])
    z = lambda o, v: (o - statistics.mean(v)) / (statistics.pstdev(v) or 1e-9)
    em = statistics.mean(nm)
    return dict(n=len(P), match=om, oe=om / em, excess=om - em, z=z(om, nm), base=em / len(P),
                low=statistics.mean(nlo) - olo, zlow=-z(olo, nlo), up=statistics.mean(nup) - oup, zup=-z(oup, nup),
                classes={c: (occ[c], occ[c] / max(statistics.mean(ncc[c]), 1e-9), occ[c] - statistics.mean(ncc[c]), z(occ[c], ncc[c]))
                         for c in ("exact", "one edit", "first glyph only")})


def inject(L, p, mix, r):
    """Copy first glyphs across d = 0 pairs: from the word above (perseveration), or with probability mix from the word below."""
    L = [(a, b, [tuple(w) for w in ws], g, s, e) for a, b, ws, g, s, e in L]
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if not (same_para(L, i - 1, i) and ok(a) and ok(b)): continue
        oa, _ = offsets(a[2]); ob, _ = offsets(b[2])
        for k in range(1, len(b[2])):
            if r.random() >= p: continue
            c = cover(a[2], oa, ob[k]); u, w = a[2][c], b[2][k]
            if r.random() < mix: a[2][c] = (w[0],) + u[1:]
            else: b[2][k] = (u[0],) + w[1:]
    return L


def call(m, ctl_ok):
    if not ctl_ok: return "control-failed: a control did not behave as fixed"
    if m["zlow"] >= 3 and m["zup"] < 2: return "supported: glancing up; only the lower word of an echo pair bends its first glyph"
    if (m["zlow"] >= 2 and m["zup"] >= 2) or m["zup"] >= 3: return "refuted: upper words bend too, as in line-for-line copying from an exemplar"
    if m["zlow"] < 2 and m["zup"] < 2: return "undecided (abstain): the echo does not bend spellings, so this test cannot tell"
    return "undecided"


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6])
    nperm = int(sys.argv[7]) if len(sys.argv) > 7 else NPERM; r = random.Random(371)
    L = lines(repo / src); rows = [("Voynich A+B", "v", measure(L, r, nperm))]; v = rows[0][2]
    print("Voynich", f"excess {v['excess']:.0f} z {v['z']:.1f} low {v['zlow']:.1f} up {v['zup']:.1f}", file=sys.stderr, flush=True)
    for name, sub in (("Voynich A", [l for l in L if l[0] == "A"]), ("Voynich B", [l for l in L if l[0] == "B"])):
        rows.append((name, "x", measure(sub, r, nperm)))
    p = v["excess"] / (v["n"] * (1 - v["base"]))
    bases = [("Latin Bible in the Voynich's lines", pour(L, [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w])),
             ("T331 generator B, seed 7", from_t331(Path(__file__).resolve().parent.parent / "results/nulls/t331_B.json")[0])]
    for name, B in bases:
        for kind, mix in (("plain", None), ("perseveration", 0.), ("both directions", .5)):
            m = measure(B if mix is None else inject(B, p, mix, r), r, nperm); rows.append((f"{name}, {kind}", kind, m))
            print(name, kind, f"z {m['z']:.1f} low {m['zlow']:.1f} up {m['zup']:.1f}", file=sys.stderr, flush=True)
    chk = {"plain": lambda m: m["zlow"] < 2 and m["zup"] < 2, "perseveration": lambda m: m["zlow"] >= 3 and m["zup"] < 2,
           "both directions": lambda m: m["zlow"] >= 2 and m["zup"] >= 2}
    ctl_ok = all(chk[k](m) for _, k, m in rows if k in chk)
    md = [f"## T371: which way does the vertical echo run? ({src})\n",
          "Pairs: non-first word and the word straight above (d = 0), no-gap lines of one paragraph, sharing a first glyph. "
          "Bend = how much less typical a word's first glyph is for the rest of the word than in chance matches "
          f"(log P(first glyph | rest), centred per glyph; null: T357 permutation, {nperm} draws). "
          f"Injected controls copy first glyphs at p = {p:.4f} per pair, the rate that gives the Voynich's excess.\n",
          "| Text | Pairs | Same first glyph | O/E | Excess | z | Lower word bend | z | Upper word bend | z |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, _, m in rows:
        md.append(f"| {name} | {m['n']} | {m['match']} | {m['oe']:.2f} | {m['excess']:+.0f} | {m['z']:.1f} | {m['low']:+.3f} | {m['zlow']:.1f} | "
                  f"{m['up']:+.3f} | {m['zup']:.1f} |")
    md += ["", "Where the echo sits (same rows; exclusive classes of the pair, observed, O/E, excess, z):\n",
           "| Text | Exact word | One edit | First glyph only |", "|---|---|---|---|"]
    for name, _, m in rows:
        md.append(f"| {name} | " + " | ".join(f"{o} ({x:.2f}, {e:+.0f}, z {zz:.1f})" for o, x, e, zz in m["classes"].values()) + " |")
    md += ["", "- Rule, fixed before the run: each plain control must show z < 2 for both bends, each perseveration control lower z >= 3 "
           "and upper z < 2, each two-way control both z >= 2, else control-failed. Then Voynich A+B: supported (glancing up) if lower z >= 3 "
           "and upper z < 2; refuted (line-for-line exemplar) if both z >= 2 or upper z >= 3; abstain if both z < 2; else undecided. "
           "A and B rows and the class table are descriptive.", f"- Verdict: {call(v, ctl_ok)}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
