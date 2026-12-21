"""T375: line-end letter forms. A scribe of the time wrote other shapes where the pen had to jump: a nasal stroke for a final m, a
final s, a suspension at the line end. If Voynich glyphs work the same way, a glyph in excess at line ends (given the rest of the word)
stands in for an ordinary glyph that is in deficit there, and the same swap recurs before a plant stem inside a line.
Per glyph: excess at a position = observed minus expected from the in-line distribution given the word's head (end side) or rest
(start side), as a share of the position's tokens; z against shuffling positions within each head. Replication: correlation of the
gap and line excess vectors, z against the same shuffle. Pairing: for line-final tokens ending in an excess glyph a, the in-line
endings of the same heads (which glyph a replaces), against the in-line tokens ending in a. Check: undoing the pairing at line ends
(a -> its partner b) should turn line-final words into words used mid-line; reported against the best other partner and against
non-form glyphs swapped to the same b, since any common ending passes it. Excess in the tables is centered on the shuffle's mean.
Usage: t375_final_forms.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md [NPERM]"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t328_gap_junction import lines  # noqa: E402
from t374_end_knows import tokens  # noqa: E402

NPERM, ALPHA, MINZ, MINEX, REPZ = 500, .5, 5., .02, 3.


def model(T):
    c, n = collections.defaultdict(collections.Counter), collections.Counter()
    for h, g, p in T:
        if p == "in": c[h][g] += 1; n[h] += 1
    return c, n


def excess(T, pos, c, n, G):
    e = collections.Counter(); k = 0
    for h, g, p in T:
        if p != pos or not n[h]: continue
        k += 1; e[g] += 1
        for x in G: e[x] -= (c[h][x] + ALPHA) / (n[h] + ALPHA * len(G))
    return {x: e[x] / max(k, 1) for x in G}, k


def shuffled(T, r):
    by = collections.defaultdict(list)
    for i, (h, g, p) in enumerate(T): by[h].append(i)
    out = list(T)
    for idx in by.values():
        ps = [T[i][2] for i in idx]; r.shuffle(ps)
        for i, p in zip(idx, ps): out[i] = (T[i][0], T[i][1], p)
    return out


def corr(a, b, G):
    x = [a[g] for g in G]; y = [b[g] for g in G]
    mx, my = statistics.mean(x), statistics.mean(y); sx = sum((v - mx) ** 2 for v in x) ** .5; sy = sum((v - my) ** 2 for v in y) ** .5
    return sum((u - mx) * (v - my) for u, v in zip(x, y)) / (sx * sy or 1e-9)


def side(T, r, nperm):
    G = sorted({g for _, g, _ in T}); c, n = model(T)
    ex = {p: excess(T, p, c, n, G) for p in ("line", "gap")}; null = {p: collections.defaultdict(list) for p in ("line", "gap")}; rc = []
    for _ in range(nperm):
        S = shuffled(T, r); cs, ns = model(S); el, _ = excess(S, "line", cs, ns, G); eg, _ = excess(S, "gap", cs, ns, G)
        for g in G: null["line"][g].append(el[g]); null["gap"][g].append(eg[g])
        rc.append(corr(ex["line"][0], eg, G))
    z = {p: {g: (ex[p][0][g] - statistics.mean(null[p][g])) / (statistics.pstdev(null[p][g]) or 1e-9) for g in G} for p in ex}
    ro = corr(ex["line"][0], ex["gap"][0], G)
    mu = {p: {g: statistics.mean(null[p][g]) for g in G} for p in ex}; ex = {p: ({g: ex[p][0][g] - mu[p][g] for g in G}, ex[p][1]) for p in ex}
    return dict(G=G, ex=ex, z=z, rep=(ro, (ro - statistics.mean(rc)) / (statistics.pstdev(rc) or 1e-9)), c=c, n=n)


def pairing(T, a, c, n, G):
    """For tokens ending in a: mean in-line distribution of their heads over the other glyphs, line-final against in-line."""
    def dist(rows):
        acc = collections.Counter(); k = 0
        for h, g, p in rows:
            cnt = c[h]; tot = sum(cnt[x] for x in G if x != a)
            if tot <= 0: continue
            k += 1
            for x in G:
                if x != a: acc[x] += cnt[x] / tot
        return {x: acc[x] / max(k, 1) for x in G if x != a}, k
    line, kl = dist([t for t in T if t[2] == "line" and t[1] == a]); inl, ki = dist([t for t in T if t[2] == "in" and t[1] == a])
    return sorted(((line[x] - inl[x], x) for x in line), reverse=True), kl, ki


def undo(L, a, b, end=True):
    """Share of line-final tokens ending (end side) or line-initial tokens starting (start side) in a whose type occurs mid-line, as written and with a -> b."""
    mid = collections.Counter(); edge = []
    for lg, pg, ws, gaps, st, en in L:
        ws = [tuple(w) for w in ws]
        if len(ws) > 2: mid.update(ws[1:-1])
        if end and not en and len(ws[-1]) >= 2 and ws[-1][-1] == a: edge.append(ws[-1])
        if not end and not st and len(ws[0]) >= 2 and ws[0][0] == a: edge.append(ws[0])
    swap = (lambda w: w[:-1] + (b,)) if end else (lambda w: (b,) + w[1:])
    return len(edge), sum(1 for w in edge if mid[w]) / max(len(edge), 1), sum(1 for w in edge if mid[swap(w)]) / max(len(edge), 1)


if __name__ == "__main__":
    repo, src, outp = Path(sys.argv[1]).resolve(), sys.argv[5], Path(sys.argv[6]); nperm = int(sys.argv[7]) if len(sys.argv) > 7 else NPERM
    r = random.Random(375); L = lines(repo / src)
    md = [f"## T375: line-end letter forms ({src})\n", f"Excess = observed minus expected from in-line use given the rest of the word, share of the position's tokens; "
          f"z against shuffling positions within each head ({nperm} draws). Paragraph edges left out.\n"]
    found = {}
    for name, sd in (("end", "end"), ("start", "start")):
        T = tokens(L, sd); R = side(T, r, nperm); G = R["G"]
        forms = [g for g in G if R["z"]["line"][g] >= MINZ and R["ex"]["line"][0][g] >= MINEX]
        found[name] = (forms, min((R["z"]["gap"][a] for a in forms), default=0.)); kl, kg = R["ex"]["line"][1], R["ex"]["gap"][1]
        md += [f"### {name.capitalize()} glyph ({kl} line-edge tokens, {kg} at stems; replication: gap vs line excess r {R['rep'][0]:+.2f}, z {R['rep'][1]:.1f})\n",
               "| Glyph | Line edge excess | z | At stems excess | z |", "|---|---:|---:|---:|---:|"]
        for g in sorted(G, key=lambda g: -abs(R["ex"]["line"][0][g]))[:12]:
            md.append(f"| `{g}` | {R['ex']['line'][0][g]:+.3f} | {R['z']['line'][g]:.1f} | {R['ex']['gap'][0][g]:+.3f} | {R['z']['gap'][g]:.1f} |")
        md.append("")
        for a in forms:
            pr, k1, k2 = pairing(T, a, R["c"], R["n"], G); b = pr[0][1]
            nb, keep, swapped = undo(L, a, b, sd == "end"); rnd = [x for x in G if x not in (a, b)]
            alt = max((undo(L, a, x, sd == "end")[2], x) for x in rnd)
            nf = statistics.mean(undo(L, g, b, sd == "end")[2] for g in G if g not in forms + [b])
            md += [f"`{a}` at the line {'end' if sd == 'end' else 'start'} replaces (in-line {'endings' if sd == 'end' else 'starts'} of the same words, "
                   f"line-edge {k1} vs in-line {k2} tokens): " + ", ".join(f"`{x}` {d:+.2f}" for d, x in pr[:3]),
                   f"Undo `{a}` -> `{b}` on {nb} line-edge words: used mid-line {keep:.0%} as written, {swapped:.0%} after the swap "
                   f"(best other partner `{alt[1]}` {alt[0]:.0%}; non-form glyphs swapped to `{b}` {nf:.0%}).\n"]
    ends, rz = found["end"]
    verdict = ("supported: line-end forms exist and recur before stems" if ends and rz >= REPZ else
               "refuted: no glyph is a line-end form" if not ends else "undecided: line-end forms do not recur before stems")
    md += [f"- Rule, fixed before the run: a line-end form is a glyph with line-end excess >= {MINEX} of tokens at z >= {MINZ} (end side). "
           f"Supported if at least one exists and each form's own excess before stems has z >= {REPZ}; refuted if none exists; else undecided. "
           "Corrected after a code review: the first run tested the whole stem vector's correlation, which other glyphs drive (F383). "
           "Pairings, the undo check and the start side are exploratory.", f"- Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
