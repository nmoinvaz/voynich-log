"""T065: edge MI excess and neighbor-relative excess per Davis hand. Usage: t065_scribes.py REPO BIBLES WORK DL"""
import re, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t045_separators import coupling  # noqa: E402
from t054_selfcite import share  # noqa: E402

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); hand = {}; lang = {}
    for raw in open(vx.REPO / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*", raw)
        if h:
            m = re.search(r"\$H=(\d)", raw); l = re.search(r"\$L=([AB])", raw)
            if m: hand[h[1]] = m[1]
            if l: lang[h[1]] = l[1]
    pg = defaultdict(lambda: defaultdict(list))
    for r in vx.lines():
        if r["page"] in hand: pg[hand[r["page"]]][r["page"]] += r["words"]
    print("| Hand | Language | Pages | Words | Edge MI excess | Neighbor-relative excess |\n|---|---|---:|---:|---:|---:|")
    for h in sorted(pg):
        pgs = list(pg[h].values()); n = sum(map(len, pgs))
        ls = "".join(sorted({lang.get(p, "?") for p in pg[h]}))
        _, e = coupling(pgs, vx.glyphs)
        rel = share(pgs) - sum(share(vx.shuffle_within(pgs, s)) for s in range(5)) / 5
        print(f"| {h} | {ls} | {len(pgs)} | {n:,} | {e:+.3f} | {rel:+.1%} |")
