"""T442e: T437 (which side of the space carries the stroke classes?) on a third transcription, descriptive.

T437 was exploratory and has no bar or controls; this repeats its statistic by import (scripts/t437_entry_side.py):
exit only (end classes x start glyphs) and entry only (end glyphs x start classes), each against 1,000 random
partitions of the same sizes; then the end glyph -> start class table (observed / expected); then glyph and entry-class
excess MI across line breaks vs spaces. T430's p < .005 is quoted for reference only. T430's controls (t442c) cover
the class-led vs identity-led separation on the same pairs.
Population: in-line rows as t442c (GC and FG lose the lines with a drawing gap in ZL or IT2a); line-break rows use the
full file, since dropping lines would join lines that are not consecutive.
Usage: t442e_t437.py REPO BIBLES WORK DL OUT_DIR NAME
"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t328_gap_junction as T  # noqa: E402
import t430_stroke_junction as J  # noqa: E402
import t437_entry_side as E  # noqa: E402
import t442_load as G  # noqa: E402
import t442c_t430 as C  # noqa: E402

if __name__ == "__main__":
    repo, dl, outd, name = Path(sys.argv[1]).resolve(), Path(sys.argv[4]), Path(sys.argv[5]), sys.argv[6]
    rnd = random.Random(E.SEED); outd.mkdir(parents=True, exist_ok=True)
    P = C.pairs_of(G.eva_path(repo, dl, name, C.NOGAP[name])); tabs = J.tables(P, rnd)
    md = [f"## T442e: T437 on {name}, descriptive\n",
          "| Text | Partition | Side | Glyph excess MI | S | Random median | Random 99.5th | p |", "|---|---|---|---:|---:|---:|---:|---:|"]
    for pname, part in J.PARTS.items():
        for side in ("exit", "entry"):
            full, s, med, q, p = E.side_share(tabs, part, side, rnd)
            md.append(f"| {name} | {pname} | {side} only | {full:.4f} | {s:.3f} | {med:.3f} | {q:.3f} | {p:.4f} |")
    ent = J.PEN[1]
    md += [f"\n### Next word's first stroke after each end glyph (observed / expected, {name})\n", "| End | Pairs | Curve | Tall | Other straight |", "|---|---:|---:|---:|---:|"]
    tot = collections.Counter(ent[p[4]] for p in P); n = len(P); by = collections.defaultdict(collections.Counter)
    for p in P: by[p[3]][ent[p[4]]] += 1
    for e in J.ENDS:
        c = by[e]; m = sum(c.values()) or 1
        md.append(f"| {e} | {m:,} | " + " | ".join(f"{c[k] / m / (tot[k] / n):.2f}" for k in ("curve", "tall", "other")) + " |")
    md.append(f"\nShares overall: curve {tot['curve'] / n:.3f}, tall {tot['tall'] / n:.3f}, other straight {tot['other'] / n:.3f}.\n")
    md += ["### Across line breaks (excess MI, nats per pair)\n", "| Text | Junction | Pairs | Glyph excess MI | Entry-class excess MI |", "|---|---|---:|---:|---:|"]
    allp = T.pairs(T.lines(G.eva_path(repo, dl, name, False)))
    for kind in ("space", "break"):
        Q = P if kind == "space" else [p for p in allp if p[0] == kind and p[3] in J.EI and p[4] in J.SI]
        tb = J.tables(Q if kind == "space" else [(k, pg, False, a, b) for k, pg, _, a, b in Q], rnd)
        md.append(f"| {name} | {kind} | {len(Q):,} | {J.excess(tb, E.IR, E.IC, len(J.ENDS), len(J.STARTS)):+.4f} | {J.excess(tb, E.IR, J.maps(J.PEN)[1], len(J.ENDS), J.maps(J.PEN)[3]):+.4f} |")
    (outd / f"t442e_{name}.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
