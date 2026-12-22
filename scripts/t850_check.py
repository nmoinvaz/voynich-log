"""Verify lag-two scores by direct pairs and raw paragraph reconstruction."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t841_check import ordered, gc, require
from t850_gate import ROOT, OUT, read


def verify(repo, dl):
    base = repo / "voynich_20261028/data"
    gc.shares.old.vx.setup(repo, dl)
    languages = {k:h.get("L") for k,h in gc.iv.read(base / "ZL3b-n.txt")[0].items()}
    clear = {(r["reading"], r["page"], int(r["first"]), int(r["last"]))
             for r in read(ROOT / "t846/inventory.csv") if r["group"]=="clear"}
    observed = read(OUT / "pairs.csv")
    draws = read(OUT / "draws.csv")
    for r in read(OUT / "score.csv"):
        name, parity = r["reading"], int(r["parity"])
        pairs, expected = [], Fraction()
        for _, page, first, last, v in ordered(base, name, languages):
            if (name,page,first,last) not in clear:
                continue
            sample = v[parity::2]
            if len(sample)<4:
                continue
            expected += Fraction(2*sum(abs(a-b) for a,b in combinations(sample,2)), len(sample))
            for i in range(parity,len(v)-2,2):
                pairs.append([name,parity,page,first,last,i+1,i+3,v[i],v[i+2],abs(v[i]-v[i+2])])
        compare = [list(x.values()) for x in observed if x["reading"]==name and int(x["parity"])==parity]
        require([[str(z) for z in x] for x in pairs]==compare, "source pairs")
        total = sum(x[-1] for x in pairs)
        require((total,len(pairs))==(int(r["sum"]),int(r["pairs"])), "pair count")
        require(f"{float(expected/len(pairs)):.7f}"==r["E"], "exact expectation")
        require(f"{float(1-total/expected):.7f}"==r["R"], "reduction")
        null = Counter(int(x["sum"]) for x in draws if x["reading"]==name and int(x["parity"])==parity)
        tail = sum(n for value,n in null.items() if value<=total)
        require(sum(null.values())==9999 and tail==int(r["lower_eq"]) and
                (1+tail)/10000==float(r["p"]), "permutation tail")
        print(name, parity, len(pairs), total, tail)


if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path(sys.argv[4]))
