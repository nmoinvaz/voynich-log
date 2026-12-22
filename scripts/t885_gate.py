"""Check page margins and exact power without measuring either edge."""
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from itertools import accumulate, permutations, product
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t784_pairsize as orig
from t824_gate import require, table
from t862_gate import cutoff, distribution

OUT = HERE.parent/"results/t885"
FROZEN = {"ZL3b":"a9d32d35cd289f89386c778aa95eedcc1b3ed1fa59b515933b58ee16e4ed52e3",
          "IT2a":"c6789305a014b3a001be257c3534615a120a5561ea6dba56f4c6112f6b3ec2c2"}


def save(name, header, rows, verify=False):
    path = OUT/(name+".csv")
    data = table(header, rows)
    if verify or "--verify" in sys.argv:
        require(path.read_bytes() == data, name)
    else:
        path.write_bytes(data)


def sample(name):
    data = orig.eligible(orig.load(Path(sys.argv[4])/"ivtff"/orig.FILE[name]))
    pages = {p:seq for p,_,seq in data}
    require(len(pages)==len(data), "duplicate page")
    return pages


def margins(pages):
    return sorted((p,1,len(s)-1,sum(a*len(s)<sum(s) for a in s)) for p,s in pages.items())


def count(pages, end):
    return sum(seq[end]*len(seq)<sum(seq) for seq in pages.values())


def fixture():
    pages = {"a":[1,2,3], "b":[2,2,2], "c":[1,1,4]}
    require(margins(pages)==[("a",1,2,1),("b",1,2,0),("c",1,2,2)], "strict ties")
    j = 0 if "--mutate=end" in sys.argv else -1
    require(count(pages,j)==0 and count(pages,0)==2, "end choice")
    w = distribution(margins(pages))
    brute = Counter(sum(p[-1] < sum(p)/len(p) for p in perm)
                    for perm in product(*(permutations(s) for s in pages.values())))
    require(set(brute)=={0,1,2} and
            all(v*sum(brute.values())==brute[i]*sum(w) for i,v in enumerate(w)), "permutations")


def gate(verify=False):
    fixture()
    rng = Random(885)
    summary, trials, counts, frozen = [], [], [], []
    ok = True
    for name, target in FROZEN.items():
        rows = margins(sample(name))
        pairs = sum(m for _,_,m,_ in rows)
        require(pairs == {"ZL3b":251,"IT2a":282}[name], "T784 pairs")
        require(sha256(repr(rows).encode()).hexdigest() == target, "frozen margins "+name)
        counts.append((name,len(rows),pairs,sum(0 < k < m+1 for _,_,m,k in rows)))
        frozen.extend((name,p,m+1,k) for p,_,m,k in rows)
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
    save("margins","reading page paragraphs below_mean",frozen,verify)
    save("coverage","reading pages pairs variable",counts,verify)
    save("gate","reading odds cutoff calls exact_probability passed",summary,verify)
    save("trials","reading odds trial synthetic_X call",trials,verify)
    print(counts,summary,"pass" if ok else "untestable")
    return ok


if __name__ == "__main__":
    if not gate():
        raise SystemExit(2)
