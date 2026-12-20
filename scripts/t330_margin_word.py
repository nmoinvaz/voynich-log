"""T330: is the left-margin guard about the opening glyph or the whole opening word? A copyist guarding against eye-skip (homeoarcton)
avoids openings that look like the one above: whole words. A glyph rule avoids only the first glyph.
D: mean edit distance between consecutive openings that share the first glyph, null permuting openings within (page, first glyph,
paragraph-first line); a word guard makes them less alike than chance (z > 0). W (identical openings, same null) and G (same glyph,
different word, null within page and line class) are reported; W has too few expected cases to decide anything.
Usage: t330_margin_word.py REPO BIBLES WORK DL OUT.md"""
import collections, functools, json, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t331_edge_chained as C  # noqa: E402
from t231_naibbe_hybrid import one_edit  # noqa: E402

T = C.T
NPERM, SEED, PLANTS = 2000, 330, (.5, 1.0)


def slots(paras):
    """Opening words by stratum key, and consecutive pairs as slot-index pairs inside a paragraph."""
    op, pairs = [], []
    for p in paras:
        base = len(op)
        for li, l in enumerate(p["lines"]):
            if l: op.append((p["page"], li == 0, tuple(l[0])))
        n = len(op) - base
        pairs += [(base + i, base + i + 1) for i in range(n - 1)]
    return op, pairs


def counts(words, pairs, near=True):
    w = s = g = 0
    for a, b in pairs:
        x, y = words[a], words[b]
        if x[0] == y[0]:
            if x == y: w += 1
            else: g += 1
        if near and x != y and one_edit(x, y): s += 1
    return w, g, s


@functools.lru_cache(maxsize=None)
def edit(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1): cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def dmean(words, pairs):
    d = [edit(words[a], words[b]) for a, b in pairs if words[a][0] == words[b][0]]
    return statistics.mean(d) if d else 0.0


def test(paras, r, nperm=NPERM):
    op, pairs = slots(paras); words = [o[2] for o in op]; ow, og, os_ = counts(words, pairs)
    sw = collections.defaultdict(list); sg = collections.defaultdict(list)
    for i, (pg, first, w) in enumerate(op): sw[(pg, first, w[0])].append(i); sg[(pg, first)].append(i)
    od = dmean(words, pairs); nw, ng, ns, nd = [], [], [], []
    for strata, keep, out in ((sw, 0, nw), (sg, 1, ng), (sg, 2, ns), (sw, 3, nd)):
        for _ in range(nperm):
            nb = words[:]
            for idx in strata.values():
                v = [words[i] for i in idx]; r.shuffle(v)
                for i, x in zip(idx, v): nb[i] = x
            out.append(dmean(nb, pairs) if keep == 3 else counts(nb, pairs, keep == 2)[keep])
    st = lambda o, nul: (o / max(statistics.mean(nul), 1e-9), (o - statistics.mean(nul)) / (statistics.pstdev(nul) or 1e-9))
    same_glyph = sum(words[a][0] == words[b][0] for a, b in pairs)
    return dict(pairs=len(pairs), same_glyph=same_glyph, W=(ow,) + st(ow, nw), G=(og,) + st(og, ng), S=(os_,) + st(os_, ns), D=(od,) + st(od, nd))


def plant(paras, frac, r):
    """Word guard planted: for a share of consecutive same-glyph openings at most two edits apart, swap the second opening with another
    opening of the same first glyph, page and line class that is at least three edits from the opening above, when one exists."""
    P = [dict(p, lines=[list(l) for l in p["lines"]]) for p in paras]; by = collections.defaultdict(list)
    for pi, p in enumerate(P):
        for li, l in enumerate(p["lines"]):
            if l: by[(p["page"], li == 0, tuple(l[0])[0])].append((pi, li))
    done = 0
    for pi, p in enumerate(P):
        for li in range(1, len(p["lines"])):
            a, b = p["lines"][li - 1], p["lines"][li]
            if a and b and tuple(a[0])[0] == tuple(b[0])[0] and edit(tuple(a[0]), tuple(b[0])) <= 2 and r.random() < frac:
                cand = [(qi, qj) for qi, qj in by[(p["page"], False, tuple(b[0])[0])] if (qi, qj) != (pi, li) and edit(tuple(a[0]), tuple(P[qi]["lines"][qj][0])) >= 3]
                if cand:
                    qi, qj = r.choice(cand); b[0], P[qi]["lines"][qj][0] = P[qi]["lines"][qj][0], b[0]; done += 1
    return P, done


def row(name, t):
    f = lambda k: f"{t[k][0]} / {t[k][1]:.2f} / {t[k][2]:.1f}"
    return f"| {name} | {t['pairs']} | {t['same_glyph']} | {t['D'][0]:.3f} / {t['D'][1]:.3f} / {t['D'][2]:.1f} | {f('W')} | {f('G')} | {f('S')} |"


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); rd = Path(sys.argv[3]).parent / "results"
    mx.setup(sys.argv[1], sys.argv[4]); hdr = T.headers(repo); rows = T.zl_lines(repo); r = random.Random(SEED)
    V = {lg: T.build(rows, lg, hdr) for lg in "AB"}; V["A+B"] = V["A"] + V["B"]
    res = {k: test(v, r) for k, v in V.items()}
    pts = {}
    for fr in PLANTS: pl, npl = plant(V["A+B"], fr, random.Random(SEED + 1)); pts[fr] = (npl, test(pl, r))
    pt = pts[1.0][1]
    negs = {}
    for lg in "AB":
        for f in ("", "_s8", "_s9"):
            d = json.loads((rd / f"nulls/t331_{lg}{f}.json").read_text()); P = [dict(p, lines=[[tuple(w) for w in l] for l in p["lines"]]) for p in d["base"]]
            negs[f"T331 {lg} seed {d['seed']}"] = test(P, r)
    neg_bad = sum(abs(t["D"][2]) >= 3 for t in negs.values())
    ctl_pos = pt["D"][2] >= 3; ctl_neg = neg_bad <= 1; ctl = ctl_pos and ctl_neg; Dz = res["A+B"]["D"][2]
    if not ctl: verdict = "control-failed"
    elif Dz >= 3: verdict = "supported: given the same first glyph, consecutive openings are less alike than chance (a word guard)"
    elif Dz < 2: verdict = "refuted: given the same first glyph, openings are as alike as chance; no full look-alike guard (a weaker one is not excluded)"
    else: verdict = "undecided"
    md = ["## T330: margin guard, glyph or whole opening word (ZL)\n",
          f"Consecutive line openings inside a paragraph. W, G, S cells are count / O/E / z, {NPERM} permutations.",
          "W: identical openings among same-first-glyph pairs, null permutes openings within (page, first glyph, paragraph-first line).",
          "G: same first glyph, different word, null permutes openings within (page, paragraph-first line).",
          "S (exploratory): openings one edit apart, not identical, same null as G.\n",
          "| Text | Pairs | Same first glyph | D (mean / O/E / z) | W | G | S |", "|---|---:|---:|---|---|---|---|"]
    md += [row(f"Voynich {k}", t) for k, t in res.items()]
    md += [row(f"Plant: A+B, {fr:.0%} of same-glyph pairs within two edits swapped apart ({n} swaps)", t) for fr, (n, t) in pts.items()]
    md += [row(f"Negative: {k}", t) for k, t in negs.items()]
    md += [f"\n- Positive control (full planted guard D z >= 3): {'pass' if ctl_pos else 'FAIL'} ({pt['D'][2]:.1f}). Detection limit: the 50% plant gives z {pts[.5][1]['D'][2]:.1f}.",
           f"- Negative control (T331 glyph-rule texts with |D z| >= 3: at most 1 of 6): {'pass' if ctl_neg else 'FAIL'} ({neg_bad}).",
           f"- Verdict (A+B): {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
