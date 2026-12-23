import argparse
import csv
import io
import os
import re
from collections import Counter
from decimal import Decimal, getcontext
from fractions import Fraction as F
from itertools import combinations, product
from math import prod
from pathlib import Path

getcontext().prec = 60
OUT = Path(__file__).resolve().parents[1] / "results/t1130"
FRAME = {
    "f70v1": (10,5), "f70v2": (19,10,1), "f71r": (10,5), "f71v": (10,5),
    "f72r1": (10,5), "f72r2": (5,15,9), "f72r3": (12,11,7), "f72v1": (20,10),
    "f72v2": (18,12), "f72v3": (18,12), "f73r": (4,16,10), "f73v": (4,16,10)
}
READINGS = ("ZL3b","IT2a")
tests = [("check","target","actual","pass")]


def check(key, target, value):
    tests.append((key,target,value,target==value))


def read(reading):
    folder = Path(os.environ["DATA"])/"ivtff"
    def lines(name):
        return (folder/(name+"-n.txt")).read_text(encoding="utf8",errors="replace").splitlines()
    pages = {m[1]:[] for row in lines("ZL3b")
             if (m:=re.match(r'<(f\w+)>\s+<![^>]*\$I=Z\b',row))}
    check(reading+" frame", sorted(FRAME), sorted(pages))
    active = False
    for row in lines(reading):
        if re.match(r'<f\w+>\s+<!',row):
            active = False
        m=re.match(r'<(f\w+)\.\d+,([@+=*&~]?)([A-Z]\w*)>\s*(.*)',row)
        if not m or m[1] not in pages:
            continue
        if not m[3].startswith('L'):
            active = False
            continue
        seq = pages[m[1]]
        if not active or not seq or m[2]=="@":
            seq.append([])
        seq[-1].append(m[4])
        active = True
    for page,sizes in FRAME.items():
        check(reading+" "+page,sizes,tuple(map(len,pages.get(page,()))))
    sizes=[len(group) for page in pages.values() for group in page]
    check(reading+' fives',15,sum(n%5==0 for n in sizes))
    check(reading+' tens',8,sizes.count(10))
    return pages


def table(name, rows, verify=False):
    buf=io.StringIO()
    csv.writer(buf,lineterminator="\n").writerows(rows)
    file=OUT/(name+".csv")
    data=buf.getvalue().encode()
    if verify:
        if file.read_bytes()!=data:
            raise SystemExit("mismatch "+name)
    else:
        file.write_bytes(data)


def require(mutation=False,verify=False):
    misses=[r for r in tests[1:] if not r[-1]]
    if misses:
        if not mutation and not verify:
            table("checks",tests)
        raise SystemExit(str(misses))
    if mutation:
        raise RuntimeError("mutation escaped")


def first(text):
    s=re.sub(r'<[^>]*>','',text)
    s=re.sub(r'\[([^]:]*):[^]]*\]',r'\1',s)
    s=re.sub("[{}']","",s).lstrip(" .,\t")
    m=re.match(r'@\d+;|c[tkpf]h|ch|sh|[a-z]',s)
    return m[0] if m else ""


def shift(row,k):
    return row[k:]+row[:k]


def matches(a,b,start=0):
    return sum(bool(x) and x==y for x,y in zip(a[start:],b[start:]))


def pool(data,drop=0):
    n=len(data[0][0])
    pairs={}
    for i,j in combinations(range(len(data)),2):
        a,b=data[i],data[j]
        for u,v in product(range(n),repeat=2):
            pairs[i,j,u,v]=F(sum(matches(shift(x,u),shift(y,v),drop)
                                 for x in a for y in b),len(a)*len(b))
    for rest in product(range(n),repeat=len(data)-1):
        r=(0,)+rest
        yield sum(pairs[i,j,r[i],r[j]] for i,j in combinations(range(len(data)),2))


def power(freq):
    total=sum(freq.values())
    tail=0
    weights=calling=Decimal(0)
    calls=0
    for s,count in sorted(freq.items(),reverse=True):
        tail+=count
        w=count*Decimal(2)**(Decimal(s.numerator)/s.denominator)
        weights+=w
        if tail*20<=total:
            calls+=count
            calling+=w
    return F(calls,total),calling/weights


def toy(mutate):
    check("units",["ckh","ch","sh","@11;","","","o"],
          [first(t) for t in ["<!10:30>{ckh}","[ch:k]","'sh","@11;","?a","","<x>o"]])
    check("unknown",0,matches([""],[""]))
    tiny=[["abc","bad"],["cbd"],["bac"]]
    expected=[]
    for i,j in product(range(3),repeat=2):
        offsets=[0,i,j]
        value=F()
        for a,b in combinations(range(3),2):
            for x,y in product(tiny[a],tiny[b]):
                for pos in range(3):
                    if x[(pos+offsets[a])%3]==y[(pos+offsets[b])%3]:
                        value+=F(1,len(tiny[a])*len(tiny[b]))
        expected.append(value)
    if mutate:
        tiny[1][0]=shift(tiny[1][0],1)
    check("all tiny phases",expected,list(pool(tiny)))
    shared={0:"a",2:"b",5:"c",7:"d"}
    planted=[[tuple(shared.get(i,f"z{k}-{i}") for i in range(10))]*size
             for k,size in enumerate([4,1,1,2])]
    scores=list(pool(planted))
    check("planted peak",24,scores[0])
    check("planted tail",True,sum(s>=scores[0] for s in scores)<=50)
    return Counter(scores)


def cluster(pages):
    keys=list(dict.fromkeys(sizes for sizes in FRAME.values() if 10 in sizes))
    return [[tuple(map(first,pages[p][sizes.index(10)])) for p,sizes in FRAME.items()
             if sizes==key] for key in keys]


def gate(label,freq,report):
    u,w=power(freq)
    check(label+" phases",1000,sum(freq.values()))
    check(label+" uniform",True,u<=F(1,20))
    if label=="plant":
        check("plant power",True,w>=Decimal(".90"))
    report.append((label,float(u),f"{w:.12f}",w>=Decimal(".80")))
    return w


def masked(data):
    return [min([[shift(x,i) for x in rings] for i in range(10)]) for rings in data]


def main(args):
    planted=toy(args.mutate)
    report=[("arm","false_call","weighted_power","meets_80_percent")]
    gate("plant",planted,report)
    require(args.mutate,args.verify)
    datasets={r:read(r) for r in READINGS}
    require(False,args.verify)
    powers=[]
    for r,pages in datasets.items():
        data=masked(cluster(pages))
        check(r+" cluster sizes",[4,1,1,2],list(map(len,data)))
        powers.append(gate(r,Counter(pool(data)),report))
    require(False,args.verify)
    table("checks",tests,args.verify or not args.gate)
    table("gate",report,args.verify or not args.gate)
    if not args.gate:
        results=[("reading","indices","S","null_mean","upper","p","call")]
        nearby=[("reading","layout","pairs","same_slot_matches_per_pair","rotated_mean_per_pair")]
        breakdown=[("reading","index","matches_weighted","known_labels","opening_counts")]
        dist=[("reading","indices","S","phases")]
        ps=[]
        for r,pages in datasets.items():
            data=cluster(pages)
            for skip in (0,1):
                values=list(pool(data,skip))
                counts=Counter(values)
                if not skip and counts!=Counter(pool(masked(data))):
                    raise SystemExit("unmask changed null")
                s=values[0]
                tail=sum(v>=s for v in values)
                if not skip:
                    ps.append(tail/len(values))
                dist.extend((r,10-skip,key,n) for key,n in sorted(counts.items()))
                results.append([r,10-skip,float(s),float(sum(values)/len(values)),
                                tail,tail/len(values),"beside" if skip else ""])
            for k,rows in enumerate(data):
                pairs=list(combinations(rows,2))
                if not pairs:
                    continue
                stat=[sum(matches(a,shift(b,i)) for a,b in pairs)/len(pairs) for i in range(10)]
                nearby.append((r,("10+5","19+10+1","20+10","4+16+10")[k],len(pairs),
                               stat[0],sum(stat)/10))
            for i in range(10):
                subset=[[x[i:i+1] for x in rings] for rings in data]
                breakdown.append((r,i+1,float(next(pool(subset))),sum(bool(x[0]) for a in subset for x in a),
                                  " ".join(f"{g}={n}" for g,n in sorted(Counter(x[0] or "?" for a in subset for x in a).items()))))
        verdict=("untestable" if min(powers)<Decimal(".8") else "supported" if max(ps)<=.05
                 else "refuted at gated strength" if min(ps)>.05 else "undecided")
        for row in results[1:]:
            if not row[-1]:
                row[-1]=verdict
        for name,rows in [("scores",results),("within",nearby),("slots",breakdown),("phases",dist)]:
            table(name,rows,args.verify)
        print(verdict)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for option in ("--gate","--verify","--mutate"):
        parser.add_argument(option,action="store_true")
    main(parser.parse_args())
