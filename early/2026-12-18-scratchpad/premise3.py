import sys, collections
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t412/scripts")
from t328_gap_junction import lines
for f in ("ZL3b-n", "IT2a-n"):
    L = lines(f"voynich_20261028/data/{f}.txt")
    for lg in "AB":
        ls = collections.Counter(); mid = collections.Counter()
        for l in L:
            if l[0] != lg or l[4] or len(l[2]) < 3: continue
            ws = l[2]
            if len(ws[0]) >= 2: ls[ws[0][0]] += 1
            for w in ws[1:-1]:
                if len(w) >= 2: mid[w[0] if w[:2] != ["q", "o"] else "qo"] += 1
        nls, nm = sum(ls.values()), sum(mid.values())
        print(f, lg, nls, nm, [(g, ls[g], mid[g], round(ls[g]/nls/(mid[g]/nm), 2)) for g, _ in mid.most_common(14)])
