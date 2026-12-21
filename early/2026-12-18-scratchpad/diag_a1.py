import sys, random
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t385/scripts")
import t385_a_lists as A
P = A.C.paragraphs(A.C.path_of(".", "ZL")); SB = A.sect(P, "S", "B")
pl, sep = A.plant_list(SB, .5, random.Random(1))
rows = A.a1(pl, random.Random(5), 200)
for x in rows:
    if x["unit"] in ("ar", ("<=2 glyphs",)): print(x)
import collections
c = collections.Counter(w for p in SB for l in p["lines"] for w in l); print("ar natural", c[("a","r")], "planted total", sum(1 for p in pl for l in p["lines"] for w in l if w == ("a","r")))
