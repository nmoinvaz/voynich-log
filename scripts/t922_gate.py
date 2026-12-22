"""Check native geometry and synthetic rational crossings before any width contrast."""
import csv
from fractions import Fraction as F
from io import StringIO
from itertools import accumulate
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import t768_echo as prior

OUT = Path(__file__).resolve().parents[1]/"results/t922"
DL = Path(sys.argv[4])
LOW, HIGH = F(1,2), F(3,2)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def save(name, header, rows):
    s = StringIO()
    w = csv.writer(s,lineterminator="\n")
    w.writerow(header.split())
    w.writerows(rows)
    dst = OUT/(name+".csv")
    if "--verify" in sys.argv:
        require(dst.read_bytes()==s.getvalue().encode(), "replay "+name)
    else:
        dst.write_bytes(s.getvalue().encode())


def geometry(above,below,k):
    lengths = list(map(len,above))
    return list(accumulate(lengths,initial=0)),sum(map(len,below[:k])),k


def partner(shape,w,shift=False):
    sums,x,k = shape
    d,n = w.denominator,w.numerator
    target = x*d+k*n
    j = len(sums)-2
    outside = target >= sums[-1]*d+j*n
    while j and target < (sums[j]+int(shift))*d+j*n:
        j -= 1
    return j,outside


def probes(shape):
    sums,x,k = shape
    cuts = {LOW,HIGH,F(1)}
    for j,u in enumerate(sums[1:],1):
        slope = k-min(j,len(sums)-2)
        if slope:
            root = F(u-x,slope)
            if LOW<=root<=HIGH:
                cuts.add(root)
    marks = sorted(cuts)
    return sorted(cuts | {(a+b)/2 for a,b in zip(marks,marks[1:])})


def walk(upper,lower,k,width):
    remaining = sum(len(w)+width for w in lower[:k])
    for j,word in enumerate(upper):
        if j==len(upper)-1:
            return j,remaining>=len(word)
        if remaining<len(word)+width:
            return j,False
        remaining -= len(word)+width


def fixture():
    cases = [
        ("tie","a b c d","aaa x x",1,{1,2}),
        ("fraction","a b c d e","aaaaaa x x",1,{3,4}),
        ("repeat","a b b","aaa x x",1,{1,2}),
        ("constant","a b c","aaaa x x",1,{2}),
        ("left","aaaaaaa b c","a a x x",2,{0}),
        ("past","a b c","aaaaaa x x",1,{2})]
    rows = []
    for label,a,b,k,indices in cases:
        upper,lower = a.split(),b.split()
        shape = geometry(upper,lower,k)
        checks = probes(shape)
        grid = {F(i,200) for i in range(100,301)} | {F(2,3),F(1),F(3,2)}
        answers = {w:walk(upper,lower,k,w) for w in grid}
        got = {partner(shape,w) for w in checks}
        require(got==set(answers.values()) and {j for j,_ in got}==indices,label)
        for w in grid | set(checks):
            require(partner(shape,w,"--mutate=shift" in sys.argv)==walk(upper,lower,k,w),
                    "shifted boundary "+label)
        if label=="fraction":
            require(F(2,3) in checks and partner(shape,F(2,3))[0]==4,"rational tie")
        if label=="tie":
            require(partner(shape,F(1))[0]==2 and partner(shape,F(1),True)[0]==1,"shift")
        rows.append((label," ".join(map(str,checks))," ".join(map(str,sorted(indices))),
                     int(any(e for _,e in got))))
    save("fixtures","toy probes partners ever_outside",rows)


def inventory(name,section):
    lines = prior.cell_rows(DL,name,section)
    pairs = []
    units = []
    for i in range(1,len(lines)):
        a,b = lines[i-1],lines[i]
        if not prior.same_para(lines,i-1,i) or not (prior.ok(a) and prior.ok(b)):
            continue
        above,below = a[2],b[2]
        size = sum(map(len,below))+len(below)-1
        for k in range(1,len(below)):
            shape = geometry(above,below,k)
            j,outer = partner(shape,F(1))
            idx = above[k][0] if k<len(above) else None
            key = b[1],min(4,5*(shape[1]+k)//max(1,size)),i%2
            row = key,below[k][0],above[j][0],idx,j,k,k==len(below)-1
            pairs.append(row)
            if idx is not None and not row[-1] and j!=k:
                units.append((row[:4],i,shape,j,outer))
    require(pairs==prior.pairs(lines),"ordered native assignments")
    require([u[0] for u in units]==prior.units(lines),"native filtered units")
    both = sum(r[3] is not None and not r[-1] for r in pairs)
    return units,(len(pairs),both,len(units),len({r[0][0][0] for r in units}))


def gate():
    fixture()
    tables = (OUT.parent/"t768/tables.md").read_text().splitlines()
    cells, rows = {}, []
    for name in prior.READINGS:
        for section in prior.SECTIONS:
            units,stats = inventory(name,section)
            total,both,n,pages = stats
            label = name+" "+section
            require(any(s.startswith(f"| {label} | {total} | {both} | {n} |") for s in tables),label)
            require(any(s.startswith(f"| {label} | {n} | {pages} |") for s in tables),"pages "+label)
            if (name,section)==prior.DECIDING:
                require(n==7989,"ZL B")
            rows.append((name,section,*stats))
            cells[name,section] = units
    save("gate","reading section pairs both eligible pages",rows)
    print(rows)
    return cells


if __name__=="__main__":
    gate()
