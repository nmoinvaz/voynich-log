import sys, collections, re
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t412/scripts")
from t328_gap_junction import lines
L = lines("voynich_20261028/data/ZL3b-n.txt")
for lg in "AB":
    ws = [tuple(w) for l in L if l[0] == lg for w in l[2]]
    voc = collections.Counter(ws)
    for X, Ys in (("cth", [("t","ch"),("ch","t")]), ("ckh", [("k","ch"),("ch","k")]), ("cph", [("p","ch")]), ("cfh", [("f","ch")])):
        fr = collections.Counter()
        for w in ws:
            if w.count(X) == 1:
                i = w.index(X); fr[(w[:i], w[i+1:])] += 1
        print(lg, X, sum(fr.values()))
        for (a, b), n in fr.most_common(12):
            tw = [ (("".join(a+Y+b)), voc[a+Y+b]) for Y in Ys]
            print("   ", "".join(a)+"_"+"".join(b), n, tw)
