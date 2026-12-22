"""Freeze interior offsets and calibrate vertical counts from their margins only."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, pairwise
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from t348_vertical_avoid import offsets
from t659_final import read, gc, glyphs
from t824_gate import require, table
import t794_paragraphs as marks

OUT = HERE.parent / "results/t853"
NAMES = ("IT2a", "ZL3b")
TALL = frozenset("k t p f ckh cth cph cfh".split())


def save(name, header, rows, check=False):
    data = table(header, rows)
    path = OUT / (name + ".csv")
    if check or "--verify" in sys.argv:
        require(path.read_bytes()==data, "replay " + name)
    else:
        path.write_bytes(data)


def inside(words, text):
    if not words or not all(words) or "<->" in text or "<~>" in text:
        return {}, 0
    units = [glyphs(w) for w in words]
    start, width = offsets(units)
    if "--mutate=space" in sys.argv:
        start = [s-i for i,s in enumerate(start)]
    flags = {}
    for i in range(1,len(words)-1):
        for j in range(1,len(units[i])-1):
            flags[start[i]+j] = int(units[i][j] in TALL)
    return flags, width


def slots(layout, cells, lang):
    keys, upper, lower = [], Counter(), Counter()
    sources, targets = defaultdict(set), defaultdict(set)
    for part in layout.parts:
        for a,b in pairwise(part):
            page = b[0]
            if page not in lang:
                continue
            require(a[0]==page and layout.loc[b]==layout.loc[a]+1, "native adjacency")
            x,_ = cells[a]
            y,width = cells[b]
            for pos in sorted(x.keys() & y.keys()):
                group = (lang[page], page, 5*pos//width, layout.loc[b]%2)
                sources[group].add(a)
                targets[group].add(b)
                keys.append((*group,a[1],b[1],pos))
                upper[group] += x[pos]
                lower[group] += y[pos]
    require(all(not (sources[g]&targets[g]) for g in sources), "line reused on both sides")
    sizes = Counter(row[:4] for row in keys)
    margins = {g:(sizes[g],upper[g],lower[g]) for g in sorted(sizes)}
    return keys, margins


def inventory(repo, dl, name, check=False):
    gc.shares.old.vx.setup(repo,dl)
    data = repo / "voynich_20261028/data"
    path = data / (name+"-n.txt")
    headers = gc.iv.read(data / "ZL3b-n.txt")[0]
    lang = {p:h["L"] for p,h in headers.items() if h.get("L") in ("A","B")}
    raw = path.read_text().splitlines()
    layout = marks.Layout(marks.parse(raw), "explicit")
    text = {(m[1],int(m[2])):m[4] for line in raw if (m:=marks.P.match(line))}
    parsed = read(path)[1]
    require([k for k in parsed if k[0] in lang]==[k for k in text if k[0] in lang],
            "P inventory")
    cells = {k:inside(w,text[k]) for k,w in parsed.items() if k[0] in lang}
    keys, margins = slots(layout,cells,lang)
    require(keys and set(g[0] for g in margins)=={"A","B"}, "empty selection")
    save(name+"_slots", "section page fifth parity upper lower offset", keys, check)
    save(name+"_margins", "section page fifth parity n upper lower",
         [[*g,*r] for g,r in margins.items()], check)
    return keys, margins, cells, sha256(path.read_bytes()).hexdigest()


def rng(name,arm,trial,purpose):
    return np.random.default_rng([853,NAMES.index(name),arm,trial,purpose])


def expectation(rows):
    return sum(Fraction(u*l,n) for n,u,l in rows)


def null(rows, draws, random):
    # The number of hits is hypergeometric within each independent exchange.
    fixed = sum(min(u,l) for n,u,l in rows if max(u,l)==n)
    variable = [(u,n-u,l) for n,u,l in rows if 0<u<n and 0<l<n]
    if not variable:
        return np.full(draws,fixed,dtype=int)
    good,bad,size = np.array(variable).T
    result = np.empty(draws,dtype=np.int64)
    for start in range(0,draws,500):
        block = result[start:start+500]
        block[:] = fixed + random.hypergeometric(good,bad,size,
                        size=(len(block),len(good))).sum(axis=1)
    return result


def assign(rows, weight, random):
    # Each successful draw removes one upper gallows from the available pool.
    n, u, l = np.array(rows).T.copy()
    hits = 0
    for i in range(max(l)):
        active = l>i
        probability = weight*u[active] / (n[active]+(weight-1)*u[active])
        drawn = random.random(len(probability)) < probability
        u[active] -= drawn
        n[active] -= 1
        hits += int(drawn.sum())
    require(np.all((0<=u)&(u<=n)), "sampling margins")
    return hits


def upper_tail(values, observed):
    return (1+int((values>=observed).sum()))/(1+len(values))


def fixture():
    words = ["ckh","achckhy","akb","tot"]
    flags,width = inside(words,"")
    require(flags=={3:0,4:1,8:1} and width==14, "space or compound")
    require(not inside(words,"<~>")[0] and not inside(words,"<->")[0] and
            not inside(["a",None,"b"],"")[0], "exclusions")
    rows = {("p",i):(i==4,i==6,False) for i in range(1,9)}
    rows["q",1] = (False,False,False)
    cells = {k:(flags,width) for k in rows}
    cells["p",5] = ({},0)
    keys,_ = slots(marks.Layout(rows,"explicit"),cells,{"p":"A","q":"B"})
    require({(r[4],r[5]) for r in keys}=={(1,2),(2,3),(7,8)}, "breaks")
    freq = Counter()
    for u in combinations(range(5),2):
        for l in combinations(range(5),3):
            freq[len(set(u)&set(l))] += 1
    toy = [(5,2,3),(2,2,1),(3,0,2)]
    mean = Fraction(sum(k*v for k,v in freq.items()),sum(freq.values()))+1
    require(mean==expectation(toy), "hypergeometric mean")
    sample = null(toy,10000,np.random.default_rng(853))
    require(set(sample)=={1,2,3} and abs(sample.mean()-float(mean))<.03, "toy exchange")
    require(upper_tail(np.array([0,1,1,2]),1)==.8, "ties")
    save("toy", "variable_hits assignments", sorted(freq.items()))


def gate(repo, dl):
    fixture()
    summary, trials = [], []
    for name in NAMES:
        keys,margins,_,digest = inventory(repo,dl,name)
        rows = list(margins.values())
        calls = [0,0]
        for arm,weight in enumerate((1,3)):
            for trial in range(1,101):
                obs = assign(rows,weight,rng(name,arm,trial,0))
                values = null(rows,999,rng(name,arm,trial,1))
                p = upper_tail(values,obs)
                calls[arm] += int(p<=.05)
                trials.append([name,weight,trial,obs,f"{p:.3f}",int(p<=.05)])
        passed = calls[0]<=10 and calls[1]>=80
        summary.append([name,len(keys),len(rows),*calls,"pass" if passed else "untestable",digest])
        print(summary[-1][:-1],flush=True)
    save("trials", "reading weight trial hits p call", trials)
    save("gate", "reading slots strata negatives plants status sha256", summary)
    require(all(r[-2]=="pass" for r in summary), "untestable")


if __name__ == "__main__":
    gate(Path(sys.argv[1]),Path(sys.argv[4]))
