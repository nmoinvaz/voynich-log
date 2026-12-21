"""T442c: T430 (do pen-stroke or Stolfi classes hold the junction?) replicated on a third transcription.

Same statistic, null, bar and controls as T430 (scripts/t430_stroke_junction.py), by import: in-line space pairs of
paragraph lines, end glyph in T430's ENDS, next first glyph in its STARTS; S = excess MI of the class pairs / excess
MI of the glyph pairs over T328's null (right glyphs permuted within page and right-word-last, 50x); p = share of
1,000 random partitions of the same sizes with S >= the real S.
Bar (T430's): class-led if p < .005; refuted if S <= the random median; otherwise undecided. Here it is applied to
the one new transcription, as a replication; the T430 verdict (undecided, from ZL and IT2a) stands.
Controls (T430's, on the new transcription's own pair count and strength): class-led and identity-led synthetic pairs,
10 runs each per partition; class-led must reach p < .005 in >= 9 of 10 and identity-led in <= 1 of 10.
Population, fixed before scoring: GC and FG have no drawing-gap marks, so their lines that have a drawing gap in ZL or
IT2a are dropped (t442_load nogap) and no junction spans a drawing. CD has its own gap marks and is used as it stands.
Descriptive (not part of the bar): ZL and IT2a restricted to the same gap-free lines, to show what the restriction
alone does; and the new transcription with all its lines (gap junctions counted as spaces).
Usage: t442c_t430.py REPO BIBLES WORK DL OUT_DIR controls|score NAME
"""
import os, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t328_gap_junction as T  # noqa: E402
import t430_stroke_junction as J  # noqa: E402
import t442_load as G  # noqa: E402

NOGAP = {"GC": True, "FG": True, "CD": False}


def pairs_of(path):
    return [p for p in T.pairs(T.lines(path)) if p[0] == "space" and p[3] in J.EI and p[4] in J.SI]


def nogap_ref(dl, f):
    """ZL or IT2a with the paragraph loci that have a drawing gap in either dropped (descriptive rows)."""
    drop = G.gap_loci(dl); src = Path(dl) / "ivtff" / f; out = Path(dl) / "ivtff_eva" / f"{f[:-4]}-nogap.txt"; keep = []
    for raw in src.read_text(encoding="utf-8").splitlines():
        m = G.V.LOCUS.match(raw)
        if m and m[4].startswith("P") and (m[1], int(m[2])) in drop: continue
        keep.append(raw)
    part = out.with_suffix(f".{os.getpid()}.part"); out.parent.mkdir(parents=True, exist_ok=True)
    part.write_text("\n".join(keep) + "\n", encoding="utf-8"); os.replace(part, out); return str(out)


IR, IC = list(range(len(J.ENDS))), list(range(len(J.STARTS)))

if __name__ == "__main__":
    repo, dl, outd, phase, name = Path(sys.argv[1]).resolve(), Path(sys.argv[4]), Path(sys.argv[5]), sys.argv[6], sys.argv[7]
    outd.mkdir(parents=True, exist_ok=True); rnd = random.Random(J.SEED)
    P = pairs_of(G.eva_path(repo, dl, name, NOGAP[name])); tabs = J.tables(P, rnd)
    target = J.excess(tabs, IR, IC, len(J.ENDS), len(J.STARTS))
    md = [f"## T442c: T430 replicated on {name} ({'gap lines of ZL/IT2a dropped' if NOGAP[name] else 'own gap marks'})\n",
          f"{len(P):,} in-line space pairs; glyph excess MI {target:.4f} nats.\n"]
    if phase == "controls":
        md += [f"### Controls (synthetic pairs, {name} size and strength)\n", "| Partition | Kind | Runs with p < .005 | Median S | Pass |", "|---|---|---:|---:|---|"]
        ok = True
        for pname, part in J.PARTS.items():
            for kind in ("class-led", "identity-led"):
                rs = [J.score(J.tables(J.synth(P, part, kind, target, rnd), rnd, False), part, rnd) for _ in range(J.NCTL)]
                hits = sum(r["p"] < .005 for r in rs); good = hits >= 9 if kind == "class-led" else hits <= 1; ok &= good
                md.append(f"| {pname} | {kind} | {hits}/{J.NCTL} | {statistics.median(r['S'] for r in rs):.2f} | {'yes' if good else 'no'} |")
                print(pname, kind, hits, file=sys.stderr, flush=True)
        md.append(f"\nControls {'passed' if ok else 'FAILED'}.\n")
        (outd / f"t442c_{name}_controls.md").write_text("\n".join(md)); print("\n".join(md)); sys.exit()
    ctl = (outd / f"t442c_{name}_controls.md").read_text()
    ok = "Controls passed" in ctl
    md += ["### Scored\n", "| Partition | Text | Pairs | Glyph excess MI (nats) | S (class share) | Random median | Random 99.5th | p |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    res = {}
    rows = [(name, P, tabs, True)]
    if NOGAP[name]:
        for f, v in (("ZL3b-n.txt", "ZL"), ("IT2a-n.txt", "IT2a")):
            Q = pairs_of(nogap_ref(dl, f)); rows.append((f"{v}, same gap-free lines (descriptive)", Q, J.tables(Q, rnd), False))
        Q = pairs_of(G.eva_path(repo, dl, name, False)); rows.append((f"{name}, all lines (descriptive)", Q, J.tables(Q, rnd), False))
    for pname, part in J.PARTS.items():
        for label, Q, tb, main in rows:
            r = J.score(tb, part, rnd)
            if main: res[pname] = r
            md.append(f"| {pname} | {label} | {len(Q):,} | {r['full']:.4f} | {r['S']:.3f} | {r['med']:.3f} | {r['q995']:.3f} | {r['p']:.4f} |")
            print(pname, label, r["p"], file=sys.stderr, flush=True)
    md.append("")
    for pname, r in res.items():
        v = "control-failed" if not ok else "class-led" if r["p"] < .005 else "refuted" if r["S"] <= r["med"] else "undecided"
        md.append(f"- {pname}, replication on {name}: **{v}**")
    (outd / f"t442c_{name}.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
