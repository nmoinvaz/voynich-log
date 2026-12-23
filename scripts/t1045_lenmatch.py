"""T1045: rebuild F392's post hoc length match and mean lengths, for which no script was committed. Uses T379's loader and units.
Length is the whole word's length in glyphs; difference per length stratum, weighted by line-initial count.
Usage: t1045_lenmatch.py REPO BIBLES WORK DL TRANSCRIPTION"""
import statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t379_lead_in import collect, lines  # noqa: E402

T, mid = collect(lines(Path(sys.argv[1]).resolve() / sys.argv[5]), "start")
print(sys.argv[5])
for g in ("sh", "ch"):
    S = [(len(rest) + 1, 1 if mid[rest] else 0, lab) for x, rest, lab in T if x == g]
    tot = w = 0
    for n in sorted({s[0] for s in S}):
        e = [h for m, h, lab in S if m == n and lab == "edge"]; i = [h for m, h, lab in S if m == n and lab == "mid"]
        if not e or not i: continue
        d = statistics.mean(e) - statistics.mean(i); tot += len(e) * d; w += len(e)
        print(f"{g} length {n}: edge {len(e)}, mid {len(i)}, difference {d:+.3f}")
    ml = {k: statistics.mean(m for m, _, lab in S if lab == k) for k in ("edge", "mid")}
    print(f"{g} length-matched difference {tot / w:+.3f} over {w} line-initial words; mean length edge {ml['edge']:.2f}, mid {ml['mid']:.2f}")
