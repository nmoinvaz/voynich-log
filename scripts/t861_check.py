"""Rebuild the circular edge list and enumerate the null mean directly."""
from collections import Counter
import csv
from fractions import Fraction
from itertools import permutations
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t861_gate import OUT, prior, require


def rows(name):
    with (OUT/(name+".csv")).open() as f:
        return list(csv.DictReader(f))


def verify(dl):
    path = dl/"ivtff/ZL3b-n.txt"
    rings = prior.t527.get_rings(path,set(prior.page_info(path)))
    expected, observed = Fraction(), []
    for j,(_,_,labels) in enumerate(rings,1):
        points = []
        for key,text in labels:
            h,m = map(int,re.match(r"<!([0-9]+):([0-9]+)>",text).groups())
            words = prior.t527.clean(text)
            points.append(((h*60+m)%720,int(key.split(".")[1]),key,
                           words[-1][-1] if words else None))
        points.sort()
        values = [r[-1] for r in points if r[-1] is not None]
        matches = Counter(a==b for a,b in permutations(values,2))
        for a,b in zip(points,points[1:]+points[:1]):
            if a[-1] is None or b[-1] is None:
                continue
            observed.append([str(j),a[2],b[2],str(int(a[-1]==b[-1]))])
            expected += Fraction(matches[True],sum(matches.values()))
    require(observed==[list(r.values()) for r in rows("edges")],"clock edges")
    n = sum(int(r[-1]) for r in observed)
    score, = rows("score")
    require(expected==Fraction(score["exact_mean"]) and n==int(score["matches"]),"count or mean")
    null = [int(r["matches"]) for r in rows("draws")]
    require(len(null)==9999 and (1+sum(x>=n for x in null))/10000==float(score["p"]),"tail")
    print(len(observed),n,expected,"verified")


if __name__=="__main__":
    verify(Path(sys.argv[4]))
