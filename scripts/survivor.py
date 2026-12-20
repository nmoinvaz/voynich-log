"""Stress-test "each Voynich word is one melodic unit". Rule fixed before running:
(a) neighbor link = mutual information between consecutive unit types, minus the mean of 5 shuffle
baselines, divided by unit entropy; (b) distinct types per 10,000 units (mean over 10k blocks).
The reading survives only if Voynich A and B are closer to at least one chant unit level than to
Latin on both measures. Usage: survivor.py REPO BIBLES WORK DL"""
import math, random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds, repeat_screen as rs, song_check as sc  # noqa: E401,E402
from two_hymns import H, mi  # noqa: E402

N = 40000

def link(units):
    r = random.Random(0); xs, ys = units[:-1], units[1:]; base = []
    for _ in range(5):
        y2 = ys[:]; r.shuffle(y2); base.append(mi(xs, y2))
    return (mi(xs, ys) - sum(base) / 5) / H(Counter(units))

def types10k(units):
    blocks = [units[i:i + 10000] for i in range(0, len(units) - 9999, 10000)]
    return sum(len(set(b)) for b in blocks) / len(blocks)

if __name__ == "__main__":
    ds.DL = Path(sys.argv[4]); repo = Path(sys.argv[1])
    vy = rs.voynich_by_language(); mu = ds.melody_units(ds.chants())
    timm = [w for l in open(repo / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#") for w in l.split()]
    rows = [("Chant neumes", mu["neume"]), ("Chant syllable melodies", mu["syllable"]), ("Chant sung words", mu["sung word"]),
            ("Latin words", rs.bible_words(rs.BIBLES / "Latin.xml")), ("Timm generator", timm),
            ("Voynich A", vy["A"]), ("Voynich B", vy["B"])]
    print("| Units | Count used | Neighbor link | Types per 10,000 |\n|---|---:|---:|---:|")
    res = {}
    for name, u in rows:
        u = list(u[:N]); res[name] = (link(u), types10k(u))
        print(f"| {name} | {len(u):,} | {res[name][0]:.1%} | {res[name][1]:,.0f} |", flush=True)
    lat = res["Latin words"]; chant = [k for k in res if k.startswith("Chant")]
    for L in ("Voynich A", "Voynich B"):
        v = res[L]
        ok = [c for c in chant if abs(v[0] - res[c][0]) < abs(v[0] - lat[0]) and
              abs(math.log(v[1] / res[c][1])) < abs(math.log(v[1] / lat[1]))]
        print(f"{L}: closer than Latin on both measures to: {', '.join(ok) or 'no chant level'} -> {'survives' if ok else 'fails'}")
