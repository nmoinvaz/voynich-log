"""Joint line null and one-arm calibration from unordered agreement data."""
import bisect
import itertools
import math
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1661_counts import align, load, read, save, twins

N = 10000
TARGET = .035


def coefficients(pairs,counts):
    active = [(a,b,counts[a],counts[b]) for _,a,b,*_ in pairs if counts[a] and counts[b]]
    n = sum(x+y for a,b,x,y in active)
    w = defaultdict(float)
    for a,b,x,y in active:
        w[a] += (x+y)/n/x
        w[b] -= (x+y)/n/y
    return w,n


def design(data,out):
    books = load(data)
    pairs = twins(books[0])
    frozen = read(out/"twins.csv")
    assert [(p[0],p[1],p[2]) for p in pairs]==[(r["family"],r["first"],r["partner"]) for r in frozen]
    lines = [sorted(it if it==zl==gc else "" for it,zl,gc in slots)
             for _,_,slots in align(books)]
    counts = Counter(w for row in lines for w in row)
    for r in frozen:
        for side in ("first","partner"):
            assert counts[r[side]]==int(r["agree_"+side])
    w,n = coefficients(pairs,counts)
    rows = [sorted(w.get(word,0.) for word in row) for row in lines]
    return [r for r in rows if r[0]!=r[-1]],n


def coordinates(m):
    return [i/(m+1)-.5 for i in range(1,m+1)]


def variance(row):
    avg = sum(row)/len(row)
    return sum((x-avg)**2 for x in row)*sum(z*z for z in coordinates(len(row)))/(len(row)-1)


def null(rows):
    rng = random.Random(1661)
    draws = [0.]*N
    for row in rows:
        x = coordinates(len(row))
        for i in range(N):
            sample = row.copy()
            rng.shuffle(sample)
            draws[i] += math.sumprod(x,sample)
    return draws


def tail(ordered,d):
    return (len(ordered)+1-bisect.bisect_left(ordered,d-1e-12))/(len(ordered)+1)


def forecast(data,out):
    rows,n = design(data,out)
    draws = null(rows)
    sd = statistics.stdev(draws)
    expected = math.sqrt(sum(map(variance,rows)))
    ordered = sorted(draws)
    table = [("index","null","shifted","p","pass")]
    hits = 0
    for i,d in enumerate(draws):
        p = tail(ordered,d+TARGET)
        hits += p<.01
        table.append((i,d,d+TARGET,p,int(p<.01)))
    save(out/"null.csv",table)
    result = (len(rows),n,N,statistics.mean(draws),expected,sd,ordered[9899],TARGET,hits,hits/N,
              int(sd>0 and hits/N>=.97))
    save(out/"forecast.csv",[("varying_lines","memberships","draws","mean","exact_sd","sample_sd",
                               "q99","shift","hits","power","pass"),result])
    print(result,flush=True)


def capacity(row):
    return sum((row[-i-1]-row[i])/6 for i in range(len(row)//2))


def planted(row,p,rng):
    m = len(row)
    rank = coordinates(m)
    rng.shuffle(rank)
    for i in range(m//2):
        j = m-1-i
        if rng.random()<p and rank[i]>rank[j]:
            rank[i],rank[j] = rank[j],rank[i]
    return math.sumprod(row,rank)


def control(data,out):
    assert read(out/"forecast.csv")[0]["pass"]=="1"
    rows,n = design(data,out)
    top = sum(map(capacity,rows))
    if top<TARGET:
        save(out/"gate.csv",[("capacity","chance","copies","hits","pass"),(top,"",0,0,0)])
        return
    chance = TARGET/top
    ordered = sorted(float(r["null"]) for r in read(out/"null.csv"))
    assert len(ordered)==N
    table = [("copy","planted_D","p","pass")]
    hits = 0
    for k in range(20):
        rng = random.Random(f"1661:plant:{k}")
        d = sum(planted(row,chance,rng) for row in rows)
        p = tail(ordered,d)
        hits += p<.01
        table.append((k,d,p,int(p<.01)))
    save(out/"control.csv",table)
    save(out/"gate.csv",[("capacity","chance","copies","hits","pass"),(top,chance,20,hits,int(hits>=18))])
    print(top,chance,hits,statistics.mean(r[1] for r in table[1:]))


def verify(mutate):
    w,n = coefficients([("g","a","b"),("h","a","c")],Counter("aabc"))
    assert n==6 and w["a"]==.5 and w["b"]==-.5
    row = [-1.,-.25,.25,1.]
    raw = []
    oriented = []
    for perm in itertools.permutations(coordinates(len(row))):
        raw.append(math.sumprod(perm,row))
        v = list(perm)
        for i in (0,1):
            v[i],v[-1-i] = sorted((v[i],v[-1-i]))
        oriented.append(math.sumprod(v,row))
    assert math.isclose(variance(row),statistics.pvariance(raw))
    assert math.isclose(capacity(row),statistics.mean(oriented))
    assert tail([-.2,.1,.2],.2)==(.75 if mutate else .5)


if __name__=="__main__":
    if sys.argv[1] in ("--verify","--mutate"):
        verify(sys.argv[1]=="--mutate")
    else:
        start = time.monotonic()
        {"forecast":forecast,"control":control}[sys.argv[3]](Path(sys.argv[1]),Path(sys.argv[2]))
        print("elapsed seconds",time.monotonic()-start)
