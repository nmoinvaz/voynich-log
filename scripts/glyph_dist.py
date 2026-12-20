"""Glyph distribution (benches ch sh cth ckh cph cfh as one glyph), paragraph text, Currier A and B.
Writes glyph_dist.json for the chart."""
import json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import repeat_screen as rs, song_check as sc  # noqa: E401,E402
vy = rs.voynich_by_language()
c = {L: Counter(g for w in vy[L] for g in sc.TOK.findall(w)) for L in "AB"}
allc = c["A"] + c["B"]
tot = {L: sum(c[L].values()) for L in "AB"}; N = sum(allc.values())
pos = Counter(); 
for L in "AB":
    for w in vy[L]:
        g = sc.TOK.findall(w)
        for i, x in enumerate(g):
            pos[(x, "alone" if len(g) == 1 else "start" if i == 0 else "end" if i == len(g) - 1 else "mid")] += 1
print(f"glyphs: A {tot['A']:,}  B {tot['B']:,}  all {N:,}; words A {len(vy['A']):,} B {len(vy['B']):,}; distinct {len(allc)}")
print("| Rank | Glyph | Count | Share | Cumulative | A | B | Start | Middle | End |\n|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|")
cum = 0; rows = []
for i, (g, n) in enumerate(allc.most_common(), 1):
    cum += n
    p = {k: pos[(g, k)] / n for k in ("start", "mid", "end", "alone")}
    if n / N >= 0.001:
        print(f"| {i} | {g} | {n:,} | {n/N:.1%} | {cum/N:.0%} | {c['A'][g]/tot['A']:.1%} | {c['B'][g]/tot['B']:.1%} | {p['start']:.0%} | {p['mid']:.0%} | {p['end']:.0%} |")
    rows.append({"glyph": g, "count": n, "A": c["A"][g] / tot["A"], "B": c["B"][g] / tot["B"]})
rare = [(g, n) for g, n in allc.most_common() if n / N < 0.001]
print("rare (<0.1%):", " ".join(f"{g}:{n}" for g, n in rare))
json.dump(rows, open(Path(__file__).parent / "glyph_dist.json", "w"))
