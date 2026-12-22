"""Check page margins and exact power without measuring either edge."""
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from itertools import accumulate, permutations, product
from pathlib import Path
from random import Random
import sys
import re

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t784_pairsize as orig
from t824_gate import require, table
from t862_gate import cutoff, distribution

OUT = HERE.parent/"results/t886"
HASH = "e7c67c31e7b752b05b99017780b9b996a27b6f533154faa6fba01f60fa9b5760"


def save(name, header, rows, verify=False):
    path = OUT/(name+".csv")
    data = table(header, rows)
    if verify or "--verify" in sys.argv:
        require(path.read_bytes() == data, name)
    else:
        path.write_bytes(data)


def replay(lines, insert=None):
    sizes = []
    active = False
    for j,(start,end) in lines.items():
        if start or j==insert:
            sizes.append(0)
            active = True
        if active:
            sizes[-1] += 1
        if end:
            active = False
    return sizes,active


def short(seq):
    return int(seq[-1]*len(seq)<sum(seq))


def sample(name):
    path = Path(sys.argv[4])/"ivtff"/orig.FILE[name]
    pages = {p:s for p,_,s in orig.eligible(orig.load(path))}
    lines = {p:{} for p in pages}
    for row in path.read_text().splitlines():
        m = re.match(r"<(f[0-9a-z]+)\.(\d+),[@+*=&-](P\w)>\s*(.*)",row)
        if m and m[1] in pages:
            j = int(m[2])
            require(j not in lines[m[1]],"duplicate P key")
            lines[m[1]][j] = "<%>" in m[4], "<$>" in m[4]
    require(all(replay(v)[0]==pages[p] for p,v in lines.items()), "T784 lengths")
    totals = len(pages),sum(map(short,pages.values()))
    require(totals=={"ZL3b":(131,33),"IT2a":(136,49)}[name],"T885 full sample")
    return lines


def union(z,i):
    return {j:(z[j][0],i[j][0]) for j in list(z)[1:] if z[j][0] or i[j][0]}


def paired():
    z,i = map(sample,orig.FILE)
    common = sorted(z.keys() & i.keys())
    aligned = [p for p in common if list(z[p])==list(i[p])]
    pairs = {p:union(z[p],i[p]) for p in aligned}
    kept = {p:v for p,v in pairs.items() if len(v)>=2}
    return (z,i),kept,(len(z),len(i),len(common),len(aligned),len(kept))


def margins(kept):
    return sorted((p,1,len(v)-1,sum(a!=b for a,b in v.values())) for p,v in kept.items())


def last(v):
    j = next(iter(v)) if "--mutate=swap" in sys.argv else next(reversed(v))
    a,b = v[j]
    return j,a!=b


def repair(lines,j):
    require(not lines[j][0],"already present")
    prefix = dict(list(lines.items())[:list(lines).index(j)])
    state = "merge" if replay(prefix)[1] else "drop"
    return state,replay(lines,j)[0]


def fixture():
    z = {1:(1,0),2:(0,0),3:(0,0),4:(1,0),5:(0,1)}
    i = dict(z)
    i[5] = (1,1)
    if "--mutate=insert" in sys.argv:
        z[3] = (1,0)
    require(union(z,i)=={4:(1,1),5:(0,1)} and last(union(z,i))==(5,True),"boundary choice")
    require(replay(z)[0]==[3,2] and repair(z,5)==("merge",[3,1,1]),"open")
    z[4] = (1,1)
    require(replay(z)[0]==[3,1] and repair(z,5)==("drop",[3,1,1]),"closed")
    seq = [[(1,1),(0,1)],[(1,1),(1,0),(0,1)],[(1,1),(1,1)]]
    w = distribution(margins({j:dict(enumerate(s)) for j,s in enumerate(seq)}))
    brute = Counter(sum(last(dict(enumerate(s)))[1] for s in group)
                    for group in product(*(permutations(s) for s in seq)))
    require(set(brute)=={0,1,2} and all(x*sum(brute.values())==brute[j]*sum(w)
                                        for j,x in enumerate(w)), "enumeration")


def gate(verify=False):
    fixture()
    _,kept,totals = paired()
    rows = margins(kept)
    require(sha256(repr(rows).encode()).hexdigest()==HASH,"pilot margins")
    save("coverage","ZL IT common aligned kept",[totals],verify)
    save("margins","page n k",[(p,m+1,k) for p,_,m,k in rows],verify)
    w = distribution(rows)
    cut = cutoff(w)
    rng = Random(886)
    trials, summary = [],[]
    for odds in (1,4):
        cdf = list(accumulate(v*odds**j for j,v in enumerate(w)))
        den = cdf[-1]
        num = den-cdf[cut-1]
        calls = 0
        for rep in range(200):
            x = bisect_right(cdf,rng.randrange(den))
            calls += x>=cut
            trials.append((odds,rep,x,int(x>=cut)))
        passed = (20*num<=den and calls<=16) if odds==1 else (5*num>=4*den and calls>=160)
        summary.append((odds,cut,calls,f"{num/den:.10f}",int(passed)))
    save("gate","odds cutoff calls exact_probability passed",summary,verify)
    save("trials","odds trial synthetic_X call",trials,verify)
    print(totals,summary)
    return all(s[-1] for s in summary)


if __name__=="__main__" and not gate():
    raise SystemExit(2)
