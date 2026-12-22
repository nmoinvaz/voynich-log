"""Recover the unsigned i-run comparison and calibrate whole-page swaps."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t412b_run_lengths as old
from t824_gate import require, table

OUT = HERE.parent / "results/t860"


def save(name, header, rows, check=False):
    data = table(header, rows)
    path = OUT / (name + ".csv")
    if check or "--verify" in sys.argv:
        require(path.read_bytes() == data, "replay " + name)
    else:
        path.write_bytes(data)


def lengths(a, b):
    runs = [old.runs([("", "", [w], [False], False, False)], "i") for w in (a,b)]
    x,y = runs
    if x and y and x[0][1] == y[0][1]:
        return x[0][2], y[0][2]
    return None


def pairs(zl, it):
    grouped = []
    for lines in (zl, it):
        pages = defaultdict(list)
        for line in lines:
            pages[line[1]].append(line)
        grouped.append(pages)
    left,right = grouped
    for pg, lines in left.items():
        if len(lines) != len(right[pg]):
            continue
        for i,(a,b) in enumerate(zip(lines,right[pg]),1):
            if len(a[2]) != len(b[2]):
                continue
            for j,(x,y) in enumerate(zip(a[2],b[2]),1):
                sizes = lengths(x,y)
                if sizes:
                    yield (a[0],pg,i,j,*sizes)


def inventory(repo, check=False):
    paths = [repo / old.FILES[k] for k in ("ZL","IT")]
    save("sources", "file sha256", [[p.name,sha256(p.read_bytes()).hexdigest()] for p in paths],check)
    z,t = [old.lines(p) for p in paths]
    reference = old.agreement(z,t,"i")
    require(reference[0]==3866 and f"{reference[1]:.3f}"=="0.018", "T412b inventory")
    n, discord = Counter(), Counter()
    for s,pg,_,_,a,b in pairs(z,t):
        n[pg,s] += 1
        discord[pg,s] += int(a != b)
    require(len({p for p,s in n}) == len(n), "section disagreement")
    require((sum(n.values()),sum(discord.values())/sum(n.values())) == reference, "unsigned sample")
    save("unsigned", "page section comparable disagreements",
         [[p,s,n[p,s],discord[p,s]] for p,s in sorted(n)],check)
    return z,t,[discord[k] for k in sorted(n) if discord[k]]


def distribution(values):
    counts = Counter({0:1})
    for v in values:
        updated = Counter()
        for k,n in counts.items():
            updated[k+v] += n
            updated[k-v] += n
        counts = updated
    require(sum(counts.values()) == 2**len(values), "mass")
    return counts


@lru_cache(maxsize=32)
def tails(values):
    freq = distribution(values)
    return {abs(d):Fraction(sum(n for k,n in freq.items() if abs(k)>=abs(d)),2**len(values))
            for d in freq}


def test(values):
    d = sum(values)
    weights = tuple(sorted(abs(v) for v in values if v))
    p = tails(weights)[abs(d)]
    return d,p,p<=Fraction(1,20)


def fixture():
    require(lengths("aiiiin","aiiiiin")== (4,4) and lengths("ain","aiin")== (1,2)
            and lengths("aiin","iin") is None and lengths("iai","iai") is None, "run frames")
    values = [1,1,2,0,-3]
    truth = Counter(sum(x*y for x,y in zip(values,signs))
                    for signs in product((-1,1),repeat=len(values)))
    require(distribution(values)==truth, "whole-page convolution")
    for d in truth:
        amount = sum(n for k,n in truth.items() if abs(k)>=abs(d))
        require(tails(tuple(values))[abs(d)]==Fraction(amount,32), "exhaustive tail")
    d,p,_ = test(values)
    require(test([-x for x in values])[:2] == (-d,p), "reversal")
    toy = test([1,1])[1]
    if "--mutate=ties" in sys.argv:
        toy = 0
    require(toy==Fraction(1,2) and test([1,-1])[1]==1, "absolute ties")
    save("toy", "difference assignments", sorted(truth.items()))


def gate(repo):
    fixture()
    z,t,counts = inventory(repo)
    for data in (z,t):
        require(old.agreement(data,data,"i")[1]==0 and
                all(a==b for *_,a,b in pairs(data,data)), "self-copy")
    random = Random(860)
    summary, trials = [], []
    for prob,sign in ((.5,0),(.85,1),(.15,-1)):
        hits = 0
        for trial in range(1,201):
            values = [n if random.random()<prob else -n for n in counts]
            d,p,call = test(values)
            hit = call and (not sign or d*sign>0)
            hits += int(hit)
            trials.append([prob,trial,d,str(p),int(call),int(hit)])
        passed = hits>=160 if sign else hits<=16
        summary.append([prob,len(counts),sum(counts),hits,"pass" if passed else "untestable"])
        print(summary[-1])
    save("trials","probability trial synthetic_D exact_p called target_call",trials)
    save("gate","probability pages disagreements target_calls status",summary)
    require(all(r[-1]=="pass" for r in summary), "untestable")


if __name__ == "__main__":
    gate(Path(sys.argv[1]))
