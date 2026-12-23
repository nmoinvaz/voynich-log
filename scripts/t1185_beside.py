"""Numbers T787's plan.md reports from before its rule was fixed. Usage: t1185_beside.py IVTFF_DIR"""
import statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t787_sheet as t  # noqa: E402

pages, hdr = t.load(Path(sys.argv[1]) / "ZL3b-n.txt")
kept = t.sheets(pages, hdr)


class NoDrop(list):
    def index(self, _): return 0


class Pages(dict):
    def __iter__(self): return iter(NoDrop(dict.keys(self)))


# equal indexes never differ by 1, so no sheet is dropped as innermost
allp = t.sheets(Pages(pages), hdr)
sizes = [n for s in allp for n in s["sizes"]]
print(f"sheets before the innermost drop {len(allp)}, after {len(kept)}")
print(f"page sizes min {min(sizes)} median {statistics.median(sizes):g} max {max(sizes)}")
for w in (.15, .20, .25):
    t.W = w
    for c, sel in t.CELLS.items():
        g = t.gate(kept, 1, sel)
        print(f"base 1 {c} plant {w:.2f} detected {g['detected']}/20 {'pass' if g['gate'] else 'fail'}")
