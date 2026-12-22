"""Test reblocking on exact small distributions before touching manuscript intervals."""
from collections import Counter
import csv
from fractions import Fraction
from io import StringIO
from math import comb
from pathlib import Path
import re
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import t663_length as base

R = HERE.parent / "results"
OUT = R / "t919"


def require(ok, why):
    if not ok:
        raise ValueError(why)


def save(name, header, rows):
    text = StringIO()
    w = csv.writer(text,lineterminator="\n")
    w.writerow(header.split())
    w.writerows(rows)
    path = OUT / (name+".csv")
    if "--verify" in sys.argv:
        require(path.read_bytes()==text.getvalue().encode(), "replay " + name)
    else:
        path.write_bytes(text.getvalue().encode())


def leaf(p):
    if p == "fRos":
        return p
    m = re.fullmatch(r"f(\d+)[rv]\d*", p)
    require(m is not None, "unresolved page " + p)
    return int(m[1])


def groups(pages, drop=False):
    records = list(enumerate(pages))
    changed = [(i,p,leaf(p)) for i,p in records]
    if drop:
        changed.pop()
    require([(i,p) for i,p,_ in changed]==records, "unit identity")
    return [g for _,_,g in changed]


def exact(n):
    mass = [(Fraction(2*k-n,n), Fraction(comb(n,k),2**n)) for k in range(n+1)]
    require(sum(w for _,w in mass)==1, "binomial mass")
    def quantile(q):
        return next(x for x,_ in mass if sum(p for y,p in mass if y<=x)>=q)
    return sum(x*w for x,w in mass),quantile(Fraction(1,40)),quantile(Fraction(39,40))


def draws(ids):
    keys = list(dict.fromkeys(ids))
    return np.random.default_rng(663).integers(len(keys),size=(2000,len(keys)))


def gate():
    pages = [f"f{i}{side}" for i in range(1,5) for side in "rv"]
    paired = groups(pages, "--mutate=drop" in sys.argv)
    require(paired == [1,1,2,2,3,3,4,4], "pairing")
    require(groups(["f12r1","f12r2","f12v","fRos"]) == [12,12,12,"fRos"], "panels")
    vals = [-1]*4+[1]*4
    expected = [exact(8),exact(4)]
    require(expected[0][0]==expected[1][0]==0 and
            expected[0][2]-expected[0][1] < expected[1][2]-expected[1][1], "width")
    result = []
    for label, keys, ref in zip(("page","leaf"),(pages,paired),expected):
        measured = base.page_ci(keys,vals)
        require(measured==tuple(map(float,ref)),label)
        result.append((label,len(set(keys)),*ref,*measured))
    single = pages[::2]
    require(np.array_equal(draws(single),draws(groups(single))), "singleton draws")
    require(base.page_ci(single,vals[::2])==base.page_ci(groups(single),vals[::2]),"singleton interval")
    try:
        groups(pages,True)
    except ValueError as exc:
        require(str(exc)=="unit identity", "wrong failure")
    else:
        raise ValueError("dropped face accepted")
    save("gate","unit blocks exact_mean exact_low exact_high mean low high",result)
    print(result,"singleton and identity checks passed")


if __name__ == "__main__":
    gate()
