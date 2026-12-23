"""T1475, exploratory: BP agreement when only bench identities are shuffled within page and plain
ones stay as written. Usage: t1475_explore.py IVTFF_DIR"""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1475_count as c
import t1475_reviewed as m

out = {}
for name, fname in c.FILES.items():
    lang, lines = m.load(f"{sys.argv[1]}/{fname}", "keep", m.BASE)
    for layout in ("AB", "A", "B"):
        ids, pages, bench, pairs = c.build(m.rows_of(lang, lines, layout, m.BASE))
        groups = c.grouped(pages, bench, [i for i in range(len(ids)) if bench[i]])
        s = c.stats(ids, pairs, groups, ("BP",), 2000, random.Random(f"1475 cond {name} {layout}"))
        out[f"{name} {layout}"] = {"D": round(s["BP"]["D"], 4), "z": round(s["BP"]["z"], 2)}
print(json.dumps(out, indent=1))
