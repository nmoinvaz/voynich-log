"""T437 (exploratory, after T430): which side of the space carries the junction's stroke classes?
T430 found the pen and Stolfi classes hold 30-56% of the junction, short of its bar. Here each side is classed alone, the other
kept as exact glyphs: exit only (end classes x start glyphs) and entry only (end glyphs x start classes), each against 1,000
random partitions of the same sizes, as in T430. Then the end glyph -> start class table (observed / expected), and the entry-only
share on Naibbe and Timm (consecutive words within 250-word pages, null permuted within page). Last, the same excess MI across
line breaks (last word of a line -> first word of the next line, null permuted within page) against spaces in the line.
Usage: t437_entry_side.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t328_gap_junction as T  # noqa: E402
import t351_chunk_solve as C  # noqa: E402
import t430_stroke_junction as J  # noqa: E402

SEED = 4302
IR, IC = list(range(len(J.ENDS))), list(range(len(J.STARTS)))


def side_share(tabs, part, side, rnd):
    rm, cm, nr, nc = J.maps(part); full = J.excess(tabs, IR, IC, len(J.ENDS), len(J.STARTS))
    f = (lambda m: J.excess(tabs, m, IC, nr, len(J.STARTS))) if side == "exit" else (lambda m: J.excess(tabs, IR, m, len(J.ENDS), nc))
    base = rm if side == "exit" else cm; s = f(base) / full; rs = []
    for _ in range(J.NRAND):
        x = base[:]; rnd.shuffle(x); rs.append(f(x) / full)
    rs.sort()
    return full, s, statistics.median(rs), rs[int(.995 * len(rs))], (1 + sum(x >= s for x in rs)) / (1 + len(rs))


if __name__ == "__main__":
    repo, out = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); rnd = random.Random(SEED)
    md = ["## T437 (exploratory): which side of the space carries the stroke classes?\n",
          "| Text | Partition | Side | Glyph excess MI | S | Random median | Random 99.5th | p |", "|---|---|---|---:|---:|---:|---:|---:|"]
    voy = {}
    for v, f in J.FILES.items():
        P = [p for p in T.pairs(T.lines(repo / "voynich_20261028/data" / f)) if p[0] == "space" and p[3] in J.EI and p[4] in J.SI]
        voy[v] = P; tabs = J.tables(P, rnd)
        for name, part in J.PARTS.items():
            for side in ("exit", "entry"):
                full, s, med, q, p = side_share(tabs, part, side, rnd)
                md.append(f"| {v} | {name} | {side} only | {full:.4f} | {s:.3f} | {med:.3f} | {q:.3f} | {p:.4f} |")
    for kind in ("naibbe", "timm"):
        P = [("space", k, False, a[-1], b[0]) for k, pg in enumerate(C.text_pages(repo, kind)) for a, b in zip(pg, pg[1:]) if a[-1] in J.EI and b[0] in J.SI]
        tabs = J.tables(P, rnd)
        for name, part in J.PARTS.items():
            full, s, med, q, p = side_share(tabs, part, "entry", rnd)
            md.append(f"| {kind.capitalize()} | {name} | entry only | {full:.4f} | {s:.3f} | {med:.3f} | {q:.3f} | {p:.4f} |")
    ent = J.PEN[1]
    md += ["\n### Next word's first stroke after each end glyph (observed / expected, ZL)\n", "| End | Pairs | Curve | Tall | Other straight |", "|---|---:|---:|---:|---:|"]
    P = voy["ZL"]; tot = collections.Counter(ent[p[4]] for p in P); n = len(P); by = collections.defaultdict(collections.Counter)
    for p in P: by[p[3]][ent[p[4]]] += 1
    for e in J.ENDS:
        c = by[e]; m = sum(c.values())
        md.append(f"| {e} | {m:,} | " + " | ".join(f"{c[k] / m / (tot[k] / n):.2f}" for k in ("curve", "tall", "other")) + " |")
    md.append(f"\nShares overall: curve {tot['curve'] / n:.3f}, tall {tot['tall'] / n:.3f}, other straight {tot['other'] / n:.3f}.\n")
    md += ["### Across line breaks (excess MI, bits per pair)\n", "| Text | Junction | Pairs | Glyph excess MI | Entry-class excess MI |", "|---|---|---:|---:|---:|"]
    for v, f in J.FILES.items():
        allp = T.pairs(T.lines(repo / "voynich_20261028/data" / f))
        for kind in ("space", "break"):
            P = [p for p in allp if p[0] == kind and p[3] in J.EI and p[4] in J.SI]
            tabs = J.tables(P if kind == "space" else [(k, pg, False, a, b) for k, pg, _, a, b in P], rnd)
            md.append(f"| {v} | {kind} | {len(P):,} | {J.excess(tabs, IR, IC, len(J.ENDS), len(J.STARTS)):+.4f} | {J.excess(tabs, IR, J.maps(J.PEN)[1], len(J.ENDS), J.maps(J.PEN)[3]):+.4f} |")
    out.parent.mkdir(parents=True, exist_ok=True); out.write_text("\n".join(md)); print("\n".join(md))
