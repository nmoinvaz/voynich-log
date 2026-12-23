"""Build the joint null without keeping any written order of interior tokens."""
import bisect
import itertools
import math
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1660_counts import forms, lines, read, sources, write

N = 10000
SHIFT = .03


def bags(data,out):
    cells = {(r["manuscript"],r["class"]):(int(r["sign"]),int(r["letters"]))
             for r in read(out/"classes.csv") if r["eligible"]=="1"}
    total = sum(a+b for a,b in cells.values())
    assert total>0
    checked = Counter()
    for ms,doc in sources(data,out/"inputs.txt"):
        for ws,_ in lines(doc):
            coefs = []
            for word in sorted(ws[1:-1]):
                c = 0.
                for key,sign in forms(word):
                    if (ms,key) in cells:
                        a,b = cells[ms,key]
                        checked[ms,key,sign] += 1
                        c += (a+b)/total*(1/a if sign else -1/b)
                coefs.append(c)
            if min(coefs)!=max(coefs):
                yield tuple(sorted(coefs))
    for (ms,key),(a,b) in cells.items():
        assert (checked[ms,key,1],checked[ms,key,0])==(a,b)


def coords(m):
    return [i/(m+1)-.5 for i in range(1,m+1)]


def variance(coefs):
    m = len(coefs)
    avg = sum(coefs)/m
    return sum((c-avg)**2 for c in coefs)*sum(x*x for x in coords(m))/(m-1)


def sample(rows):
    rng = random.Random(1660)
    null = [0.]*N
    for row in rows:
        places = coords(len(row))
        for i in range(N):
            copy = list(row)
            rng.shuffle(copy)
            null[i] += math.sumprod(places,copy)
    return null


def tail(sorted_abs,d):
    n = len(sorted_abs)
    return (1+n-bisect.bisect_left(sorted_abs,abs(d)-1e-12))/(n+1)


def forecast(data,out):
    rows = list(bags(data,out))
    exact = math.sqrt(sum(variance(row) for row in rows))
    null = sample(rows)
    sd = statistics.stdev(null)
    ordered = sorted(map(abs,null))
    table = [("draw","null_D","shifted_D","two_sided_p","pass")]
    hits = 0
    for i,d in enumerate(null):
        p = tail(ordered,d+SHIFT)
        hits += p<.01
        table.append((i,d,d+SHIFT,p,int(p<.01)))
    result = (len(rows),N,statistics.mean(null),exact,sd,-2.5*sd,2.5*sd,SHIFT,hits,hits/N,.97,
              "pass" if sd>0 and hits/N>=.97 else "control-failed")
    write(out/"null.csv",table)
    write(out/"forecast.csv",[("varying_lines","draws","mean","exact_sd","sd","low","high",
                               "shift","passing","power","bar","outcome"),result])
    print(result)


def verify(mutate):
    row = [1.,0.,0.,-1.]
    full = [math.sumprod(perm,coords(4)) for perm in itertools.permutations(row)]
    assert math.isclose(variance(row),statistics.pvariance(full))
    assert math.isclose(math.sumprod(coords(4),row),-.6)
    assert tail([.1,.2,.3],-.2)==(.5 if mutate else .75)
    assert tail([.1,.2,.3],.2)==tail([.1,.2,.3],-.2)


if __name__=="__main__":
    if sys.argv[1] in ("--verify","--mutate"):
        verify(sys.argv[1]=="--mutate")
    else:
        start = time.monotonic()
        forecast(Path(sys.argv[1]),Path(sys.argv[2]))
        print("elapsed seconds",time.monotonic()-start)
