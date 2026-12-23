"""T1124: compare the T460 replay with results/t460 and the F543 claims. Usage: t1124_compare.py WT"""
import json, sys
from pathlib import Path

wt = Path(sys.argv[1])
old = json.loads((wt / "results/t460/h2.json").read_text())
new = json.loads((wt / "results/t1124/replay/h2.json").read_text())
rows = []


def add(src, claim, a, b, tol=5e-4):
    rows.append((src, claim, a, b, "yes" if abs(a - b) <= tol else "NO"))


cells = [(t, k, i) for t in old for k in ("single", "glyph") for i in range(4)]
exact = sum(old[t][k][i] == new[t][k][i] for t, k, i in cells) + sum(old[t]["n"] == new[t]["n"] for t in old)
print(f"h2.json: {exact} of {len(cells) + len(old)} values (all floats and n) identical\n")
for t in ("Voynich ZL", "Naibbe", "Timm", "Latin Bible plain", "Latin Pliny plain", "GC2a (v101)"):
    for k in ("single", "glyph"):
        for i, nm in ((0, "H1"), (1, "h2")):
            if t in ("Latin Bible plain", "Latin Pliny plain", "GC2a (v101)") and k == "glyph" and nm == "H1": continue
            add("h2.json", f"{t} {nm} {k}", old[t][k][i], new[t][k][i], 0)
v = new["Voynich ZL"]; nb = new["Naibbe"]; tm = new["Timm"]
add("F543", "Voynich ZL h2 single 2.107", 2.107, v["single"][1])
add("F543", "Voynich ZL h2 glyph 2.234", 2.234, v["glyph"][1])
add("F543", "Voynich ZL H1 3.871", 3.871, v["single"][0])
add("F543", "Naibbe h2 single 2.080", 2.080, nb["single"][1])
add("F543", "Naibbe h2 glyph 2.165", 2.165, nb["glyph"][1])
add("F543", "Timm h2 single 2.023", 2.023, tm["single"][1])
add("F543", "Timm h2 glyph 2.172", 2.172, tm["glyph"][1])
add("F543", "Timm glyph off .169", .169, abs(tm["glyph"][1] - tm["glyph"][3]))
add("F543", "Bible plain h2 3.313", 3.313, new["Latin Bible plain"]["single"][1])
add("F543", "Pliny plain h2 3.412", 3.412, new["Latin Pliny plain"]["single"][1])
add("F543", "GC2a v101 h2 2.550", 2.550, new["GC2a (v101)"]["single"][1])
add("h2.md Limits", "GC2a .44 above ZL single", .44, new["GC2a (v101)"]["single"][1] - v["single"][1], 6e-3)
add("h2.md Limits", "ZL B .17 from ZL all, glyph", .17, abs(new["Voynich ZL B"]["glyph"][3] - new["Voynich ZL B"]["glyph"][1]), 6e-3)
add("h2.md Verdict", "Timm fails by .019 on glyph", .019, abs(tm["glyph"][1] - tm["glyph"][3]) - .15, 1e-3)
print("| Source | Claim | Logged | Replayed | Match |\n|---|---|---:|---:|---|")
for r in rows: print(f"| {r[0]} | {r[1]} | {r[2]:.3f} | {r[3]:.3f} | {r[4]} |")
