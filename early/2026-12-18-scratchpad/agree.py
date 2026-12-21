import sys, collections
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t412/scripts")
from t328_gap_junction import lines
from t412b_run_lengths import runs
Z = lines("voynich_20261028/data/ZL3b-n.txt"); I = lines("voynich_20261028/data/IT2a-n.txt")
bz, bi = collections.defaultdict(list), collections.defaultdict(list)
for l in Z: bz[l[1]].append(l)
for l in I: bi[l[1]].append(l)
for g in "ei":
    same = diff = 0; dz = collections.Counter()
    for pg in bz:
        if len(bz[pg]) != len(bi.get(pg, [])): continue
        for a, b in zip(bz[pg], bi[pg]):
            if len(a[2]) != len(b[2]): continue
            ra = runs([(a[0], pg, [w], [False], 0, 0) for w in a[2]][0:0] or [(a[0], pg, a[2], a[3], a[4], a[5])], g)
            rb = runs([(b[0], pg, b[2], b[3], b[4], b[5])], g)
            fa = {(i): t for i, t in enumerate(ra)}
            # pair words by index: recompute per word
            for wa, wb in zip(a[2], b[2]):
                ta = runs([(a[0], pg, [wa], [False], 0, 0)], g); tb = runs([(b[0], pg, [wb], [False], 0, 0)], g)
                if ta and tb and ta[0][1] == tb[0][1]:
                    if ta[0][2] == tb[0][2]: same += 1
                    else: diff += 1; dz[(ta[0][2], tb[0][2])] += 1
    print(g, "same frame pairs", same + diff, "length differs", diff, round(diff / (same + diff), 4), dz.most_common(5))
