"""Check paired runs with maximal substrings and a subset-sum distribution."""
from collections import Counter,defaultdict
import csv
from fractions import Fraction
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t860_gate import OUT, old, require
from t442_ivtff import read


def rows(name):
    with (OUT/(name+".csv")).open() as f:
        return list(csv.DictReader(f))


def probability(values):
    weights = [abs(v) for v in values]
    coeff = [1]
    for w in weights:
        coeff = [a+b for a,b in zip(coeff+[0]*w,[0]*w+coeff)]
    limit = abs(sum(values))
    total = sum(weights)
    return Fraction(sum(n for j,n in enumerate(coeff) if abs(2*j-total)>=limit),2**len(weights))


def lines(path, mode):
    groups = defaultdict(dict)
    if mode=="T412b":
        for _,pg,words,*_ in old.lines(path):
            groups[pg][len(groups[pg])+1] = ["".join(w) for w in words]
    else:
        for r in read(path)[1]:
            if r["ltype"].startswith("P"):
                groups[r["page"]][r["num"]] = ["".join(t) for t in r["toks"]]
    return groups


def verify(repo):
    paths = [repo/old.FILES[k] for k in ("ZL","IT")]
    lang = {p:h.get("L") for p,h in read(paths[0])[0].items()}
    frame = re.compile("([a-hj-z]*)(i+)([a-hj-z]*)")
    events = set()
    for mode in ("T412b","numeric"):
        left,right = [lines(p,mode) for p in paths]
        n, plus, minus = Counter(),Counter(),Counter()
        for pg in left.keys() & right.keys():
            a,b = left[pg],right[pg]
            if lang.get(pg) not in ("A","B") or (mode=="T412b" and len(a)!=len(b)):
                continue
            for i in a.keys() & b.keys():
                if len(a[i])!=len(b[i]):
                    continue
                for j,(x,y) in enumerate(zip(a[i],b[i]),1):
                    u,v = frame.fullmatch(x),frame.fullmatch(y)
                    if u and v and (u[1],u[3])==(v[1],v[3]):
                        r,s = min(4,len(u[2])),min(4,len(v[2]))
                        n[pg] += 1
                        plus[pg] += r>s
                        minus[pg] += s>r
                        if r!=s:
                            events.add((mode,lang[pg],pg,str(i),str(j),str(r),str(s)))
        for row in rows("score"):
            if row["sample"]!=mode:
                continue
            pages = [p for p in n if row["section"] in (lang[p],"pooled")]
            counts = [sum(c[p] for p in pages) for c in (n,plus,minus)]
            require(counts==[int(row[k]) for k in ("comparable","ZL_longer","IT_longer")],"counts")
            p = probability([plus[k]-minus[k] for k in pages])
            require(p==Fraction(row["exact_p"]), "subset probability")
            print(mode,row["section"],counts,p)
    require(events=={tuple(r.values()) for r in rows("differences")},"discordance locations")


if __name__=="__main__":
    verify(Path(sys.argv[1]))
