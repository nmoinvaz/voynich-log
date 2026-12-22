"""Frozen word spans at shared drawing cuts, with an independent T793 check."""
from dataclasses import dataclass
import csv
from itertools import accumulate
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
OUT = HERE.parent/"results/t798"
sys.path.insert(0,str(HERE))
import t442_ivtff as iv
from t783_comments import sources


def check(ok,message):
    if not ok:
        raise ValueError(message)


@dataclass
class Line:
    stream: tuple
    boundaries: dict
    literal: set
    ordinary: set


def line(text):
    tokens,seps,_,_ = iv.tokens(text)
    ends = [0,*accumulate(len(t) for t in tokens)]
    cuts = {ends[i]:(i,ends[i-1],ends[i+1]) for i in range(1,len(tokens))}
    literal = set()
    clean = iv.clean_text(text)
    for gap in re.finditer("<->",clean):
        before = iv.tokens(clean[:gap.start()])[0]
        offset = sum(map(len,before))
        if offset in cuts:
            literal.add(offset)
    ordinary = {ends[i] for i in range(1,len(tokens)) if seps[i] in (".",",")}
    check(not literal & ordinary,"mixed boundary")
    return Line(sum(tokens,()),cuts,literal,ordinary)


def read(path):
    result = {}
    for s in path.read_text().splitlines():
        m = iv.LOCUS.match(s)
        if not m or not m[4].startswith("P"):
            continue
        k = m[1],int(m[2])
        check(k not in result,"duplicate P")
        result[k] = line(m[5])
    return result


def joint(a,b):
    return a.literal & b.literal if a.stream==b.stream else set()


def agreement(a,b,i):
    check(a.stream==b.stream and i in a.boundaries and i in b.boundaries,"not shared")
    _,l,r = a.boundaries[i]
    _,u,v = b.boundaries[i]
    return (int(l==u),int(r==v),int(l==u and r==v),int(l!=u and r!=v))


def bins(a,i):
    _,l,r = a.boundaries[i]
    return min(i-l,5),min(r-i,5)


def controls(a,b,i):
    return sorted(j for j in a.ordinary & b.ordinary if bins(a,j)==bins(a,i))


def fixture(fault):
    a = line("aa.b<->c.d.e<~>f")
    b = line("a.ab<->c.d.e<~>f" if fault!="switch" else "aa.b<->c.d.e<~>f")
    check(joint(a,b)=={3} and agreement(a,b,3)==(0,1,0,0),"switched left boundary")
    c = line("aa.b<->x.d.e<~>f" if fault!="glyph" else "aa.b<->c.d.e<~>f")
    check(not joint(a,c),"changed stream")
    d = line("a.a.b<->cd.e<~>f")
    check(joint(a,d)=={3} and a.boundaries[3][0]!=d.boundaries[3][0] and
          agreement(a,d,3)==(1,0,0,0),"shifted index")
    check(controls(a,b,3)==[4,5],"ordinary only")
    check(bins(line("aabbcc<->aabbb"),6)==(5,5),"bin cap")
    check(agreement(a,line("aab<->cd.e.f"),3)==(0,0,0,1),"neither")
    check(agreement(a,a,3)==(1,1,1,0),"both")


def baseline(dl,fault=""):
    fixture(fault)
    files = sources(dl)
    zl,it = (read(files[code][0]) for code in ("3b","IT2a-n"))
    expected = set()
    with (OUT.parent/"t793/alignment.csv").open() as f:
        for row in csv.DictReader(f):
            if (row["edition"],row["scope"],row["status"],row["stream"])!=("IT2a-n","literal","moved","same"):
                continue
            if row["ZL_glyph"]==row["glyph"]:
                pg,num = row["locus"].split(".")
                expected.add(((pg,int(num)),int(row["glyph"]),int(row["ZL_word"]),int(row["word"])))
    observed = set()
    for k in sorted(zl.keys() & it.keys()):
        a,b = zl[k],it[k]
        # Original alignment cancels equal word offsets before pairing residuals.
        def by_index(x):
            return {x.boundaries[i][0]:i for i in x.literal}
        x,y = by_index(a),by_index(b)
        for p,q in zip(sorted(x.keys()-y.keys()),sorted(y.keys()-x.keys())):
            if x[p]==y[q] and x[p] in joint(a,b):
                observed.add((k,x[p],p,q))
    if fault=="drop":
        observed.remove(min(observed))
    check(len(expected)==51 and observed==expected,"T793 exact set")
    return zl,it,observed


if __name__=="__main__":
    _,_,moves = baseline(Path(sys.argv[1]),sys.argv[2] if len(sys.argv)>2 else "")
    print("Synthetic checks passed. Exact T793 spacing-only moves:",len(moves))
