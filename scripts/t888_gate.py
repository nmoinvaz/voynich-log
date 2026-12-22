"""Check page margins and exact power without measuring overlap."""
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from itertools import accumulate, permutations, product
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t760_heads as h
from collections import defaultdict
import re
from t824_gate import require, table
from t862_gate import cutoff, distribution

OUT = HERE.parent/"results/t888"
FROZEN = {"ZL":"3a954233c40dba08efcf16d2d562a5de180655ee3424bd1906b188ccdb9933f7",
          "IT2a":"5def87c79928e99b91c5699aeb151cab76831aaa1812e5841aa9e38dd22a977c"}


def save(name, header, rows, verify=False):
    path = OUT/(name+".csv")
    data = table(header, rows)
    if verify or "--verify" in sys.argv:
        require(path.read_bytes() == data, name)
    else:
        path.write_bytes(data)


def select(seq):
    return [(n,g) for n,g in seq[1:] if g in ("p","f","k","t")]


def sample(name):
    path = Path(sys.argv[4])/"ivtff"/h.READINGS[name]
    rows = h.marked(path)
    pages = defaultdict(list)
    for para in h.paragraphs(rows):
        row = rows[para[0]]
        if row[4]:
            pages[row[1]].append((len(para),h.classify(row[2])))
    return {p:use for p,s in pages.items() if len(use:=select(s))>=2}


def long(seq):
    total = sum(n for n,_ in seq)
    return [n*len(seq)>=total if "--mutate=tie" in sys.argv else n*len(seq)>total for n,_ in seq]


def margins(pages):
    return sorted((p,sum(long(s)),len(s)-sum(long(s)),sum(g in ("p","f") for _,g in s))
                  for p,s in pages.items())


def fixture():
    fault = "class" if "--mutate=bench" in sys.argv else None
    seq = select([(j,h.classify(w,fault)) for j,w in enumerate(["o","p","f","k","cth"])])
    require(seq==[(1,"p"),(2,"f"),(3,"k")],"first removal and bench")
    pages = {"A":seq,"B":[(2,"p"),(2,"t")],"C":[(1,"f"),(3,"k"),(3,"p")]}
    require(margins(pages)==[("A",1,2,2),("B",0,2,1),("C",2,1,2)],"strict ties")
    w = distribution(margins(pages))
    opts = [permutations([g for _,g in s]) for s in pages.values()]
    brute = Counter(sum(g in ("p","f") and n>sum(a for a,_ in s)/len(s)
                        for s,ls in zip(pages.values(),order) for (n,_),g in zip(s,ls))
                    for order in product(*opts))
    require(set(brute)=={1,2,3} and all(v*sum(brute.values())==brute[i]*sum(w)
                                         for i,v in enumerate(w)), "permutations")


def gate(verify=False):
    fixture()
    rng = Random(888)
    summary, trials, counts, frozen = [], [], [], []
    ok = True
    for name, target in FROZEN.items():
        rows = margins(sample(name))
        require(sha256(repr(rows).encode()).hexdigest() == target, "frozen margins "+name)
        counts.append((name,len(rows),sum(a*b>0 and 0<k<a+b for _,a,b,k in rows)))
        frozen.extend((name,*r) for r in rows)
        w = distribution(rows)
        cut = cutoff(w)
        for odds in (1,2):
            cdf = list(accumulate(v*odds**i for i,v in enumerate(w)))
            den = cdf[-1]
            num = den-cdf[cut-1]
            calls = 0
            for rep in range(200):
                x = bisect_right(cdf,rng.randrange(den))
                calls += x>=cut
                trials.append((name,odds,rep,x,int(x>=cut)))
            passed = (20*num<=den and calls<=16) if odds==1 else (5*num>=4*den and calls>=160)
            ok &= passed
            summary.append((name,odds,cut,calls,f"{num/den:.10f}",int(passed)))
    save("margins","reading page long other pf",frozen,verify)
    save("coverage","reading pages variable",counts,verify)
    save("gate","reading odds cutoff calls exact_probability passed",summary,verify)
    save("trials","reading odds trial synthetic_X call",trials,verify)
    print(counts,summary,"pass" if ok else "untestable")
    return ok


if __name__ == "__main__":
    if not gate():
        raise SystemExit(2)
